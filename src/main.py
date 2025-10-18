# جميع الحقوق محفوظة للمربمج العراقي محمد

# احضار المكاتب المطلوبة
import sqlite3 as sql
import requests, os
from flet import Page, RoundedRectangleBorder, FontWeight,MainAxisAlignment, ButtonStyle, ThemeMode, FilledButton, CrossAxisAlignment, Text, Image, TextField, ElevatedButton, TextButton, Row, Ref, Colors, Icons, Column, ProgressRing, IconButton, ListTile, ListView, TextAlign, AppBar, PopupMenuButton, PopupMenuItem, Checkbox, Container, Stack
import uuid  # لإنشاء id فريد
from datetime import datetime
import flet as ft
import time, random, string, base64,hashlib
from threading import Thread
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class Firebase:
    def __init__(self, url: str):
        self.url = url.rstrip('/')
    
    def _make_url(self, path: str):
        """بناء الرابط مع .json"""
        return f'{self.url}/{path}.json'
    
    def get(self, path: str):
        try:
            response = requests.get(self._make_url(path))
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': 'Connection error',
                'details': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {e}'
            }
    
    def add(self, path: str, data: dict):
        """إضافة بيانات بمفتاح تلقائي (POST) - ينشئ مفتاح عشوائي"""
        try:
            response = requests.post(self._make_url(path), json=data)
            response.raise_for_status()

            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': 'Connection error',
                'details': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {e}'
            }
    
    def set(self, path: str, name: str, data: dict):
        """إضافة بيانات باسم محدد (PUT)"""
        try:
            # ندمج المسار مع الاسم المطلوب
            full_path = f"{path}/{name}"
            response = requests.put(self._make_url(full_path), json=data)
            response.raise_for_status()

            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': 'Connection error',
                'details': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {e}'
            }
        
    def remove(self, path: str):
        """حذف بيانات من مسار محدد"""
        try:
            response = requests.delete(self._make_url(path))
            response.raise_for_status()

            return {
                'success': True,
                'message': f'Done delete the data from {path}',
                'status_code': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': 'Connection error',
                'details': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {e}'
            }
        
    def update(self, path: str, data: dict):
        """تحديث بيانات جزئي (PATCH)"""
        try:
            response = requests.patch(self._make_url(path), json=data)
            response.raise_for_status()

            return {
                'success': True,
                'data': response.json(),
                'status_code': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': 'Connection error',
                'details': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {e}'
            }
    
    def find_user_by_email(self, email: str):
        """البحث عن المستخدم بواسطة الإيميل"""
        try:
            # جلب جميع المستخدمين
            response = requests.get(self._make_url("users"))
            response.raise_for_status()
            
            users = response.json()
            
            if not users:
                return None
            
            # البحث في جميع المستخدمين
            for user_id, user_data in users.items():
                if user_data and user_data.get("mail") == email:
                    return {
                        "user_id": user_id,
                        "user_data": user_data
                    }
            
            return None
            
        except Exception as e:
            print(f"خطأ في البحث: {e}")
            return None
    
    def change_password_by_email(self, email: str, new_password: str):
        """تغيير كلمة المرور بناءً على الإيميل"""
        
        # البحث عن المستخدم بواسطة الإيميل
        user_info = self.find_user_by_email(email)
        
        if not user_info:
            return {
                'success': False,
                'error': f'لم يتم العثور على مستخدم بالإيميل: {email}'
            }
        
        user_id = user_info["user_id"]
        username = user_info["user_data"].get("username", "غير معروف")

        # تغيير كلمة المرور
        path = f"users/{user_id}"
        update_data = {
            "password": new_password
        }
        
        result = self.update(path, update_data)
        
        if result['success']:
            result['message'] = f'تم تغيير كلمة المرور للمستخدم {username} بنجاح'
            result['user_id'] = user_id
            result['username'] = username
        
        return result


url = "https://scwe-11-default-rtdb.firebaseio.com"
database2 = Firebase(url=url)

SQL_BLACKLIST = [
    # أوامر DDL (تعريف البيانات)
    'CREATE', 'ALTER', 'DROP', 'TRUNCATE', 'RENAME',
    
    # أوامر DML (معالجة البيانات)
    'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'MERGE',
    
    # أوامر DCL (تحكم البيانات)
    'GRANT', 'REVOKE',
    
    # أوامر TCL (تحكم المعاملات)
    'COMMIT', 'ROLLBACK', 'SAVEPOINT',
    
    # أوامر أخرى
    'UNION', 'JOIN', 'INNER', 'OUTER', 'LEFT', 'RIGHT',
    'WHERE', 'FROM', 'INTO', 'VALUES', 'SET',
    'GROUP BY', 'ORDER BY', 'HAVING',
    'AND', 'OR', 'NOT', 'LIKE', 'IN', 'BETWEEN',
    'EXISTS', 'ANY', 'ALL', 'SOME',
    'DISTINCT', 'LIMIT', 'OFFSET',
    'CASE', 'WHEN', 'THEN', 'ELSE', 'END',
    
    # دوال SQL
    'COUNT', 'SUM', 'AVG', 'MIN', 'MAX',
    'UPPER', 'LOWER', 'LENGTH', 'SUBSTR',
    'NOW', 'CURRENT_DATE', 'CURRENT_TIME',
    
    # كلمات خطيرة
    'EXEC', 'EXECUTE', 'SCRIPT', 'SCRIPTING',
    'TABLE', 'DATABASE', 'INDEX', 'VIEW',
    'PROCEDURE', 'FUNCTION', 'TRIGGER',
    
    # حقن SQL
    'OR 1=1', 'OR 1=1--', "' OR '1'='1",
    'UNION SELECT', 'DROP TABLE', ';--',
    
    # كلمات SQLite خاصة
    'sqlite_master', 'sqlite_temp_master'
]


# 1️⃣ كلمة المرور من اختيارك
password = b"hello world 1234"

# 2️⃣ قيمة salt (عشوائية لتوليد مفتاح فريد)
salt = b"mysalt_1234"  # يفضل تخزينها مع البيانات لا تغييرها لاحقاً

# 3️⃣ إنشاء KDF لاشتقاق المفتاح من كلمة المرور
kdf = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=32,     # Fernet requires 32 bytes
    salt=salt,
    iterations=390000,  # عدد المرات لجعل التوليد أبطأ وأصعب للكسر
)

# 4️⃣ اشتقاق المفتاح وتحويله إلى Base64
key = base64.urlsafe_b64encode(kdf.derive(password))

# 5️⃣ إنشاء كائن Fernet بالمفتاح
cipher = Fernet(key)

# دالة تشفير البيانات
def encrypt(data):
    try:
        return cipher.encrypt(data.encode('utf-8')).decode()
    except:
        return ''

# دالة فك تشفير البيانات
def decrypt(data):
    try:
        return cipher.decrypt(data.encode('utf-8'))
    except:
        return ''
# دالة انشاء تايبل قواعد البيانات
def create_table():
    connect = sql.connect('data.db',
                          check_same_thread=False)
    cursor = connect.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, 
                   password TEXT,
                   mail TEXT,
                   date TEXT)''')
    connect.commit()
    cursor.close()
    connect.close()

def revers_ip():
    return requests.get('https://raw.githubusercontent.com/MohammedHamzaPr/server/refs/heads/main/aa.txt').text.strip('\n')
server_ip = revers_ip()

def check_server():
    try:
        if database2.get('work')['data'] == 'yes':
            return False
        else:
            return True
    except:
        return True

# دوال التنقلات بين صفحات التطبيق
def splash(page:Page):
    page.clean()
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.vertical_alignment = MainAxisAlignment.CENTER
    
    page.add(Text('...جاري التحميل',
                  color=Colors.BLUE,
                  size=18,
                  weight=FontWeight.BOLD),
                 Text(''),
                 ProgressRing(width=50,
                 height=50,
                 color=Colors.BLUE))
    
    page.update()
    time.sleep(1)

def navigate_to_login(page: Page):
    page.appbar = None
    splash(page)
    page.clean()
    main(page)

def start(page:Page):
    global server
    page.clean()
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.vertical_alignment = MainAxisAlignment.CENTER
    
    load = Text('...جاري التحقق من اتصالك بالأنترنت',
                  color=Colors.BLUE,
                  size=18,
                  weight=FontWeight.BOLD,
                  rtl=True)
    
    page.add(
        load
        ,
                 Text(''),
                 ProgressRing(width=50,
                 height=50,
                 color=Colors.BLUE)
    )
    page.update()
    server = check_server()

    if server:
        load.value = 'لا يوجد لديك اتصال بالأنترنت او ان السيرفر تحت التطوير الرجاء تحديث بيانات فيما بعد\n لا يمكنك انشاء حساب جديد ولا يمكنك اعادة تعين كلمة مرور حسابك في حال عدم وجود أنترنت'
        load.color = Colors.RED
        load.size = 14
        page.update()
        time.sleep(4)
    else:
        load.value = 'تم التحقق بنجاح ولديك أنترنت'
        load.color = Colors.BLUE
        page.update()
        time.sleep(1)
    navigate_to_login(page)

def update_data_user_page(page: Page, username):
    # إنشاء ProgressRing مخفي في البداية
    connect = sql.connect('data.db',
                          check_same_thread=False)
    cursor = connect.cursor()
    progress_ring = ProgressRing(
        width=100,
        height=100,
        stroke_width=4,
        visible=False
    )
    
    # الصورة الأصلية
    refresh_icon = Image(
        'assets/refresh.png',
        width=100, 
        height=100,
        color=Colors.WHITE
    )
    
    # حاوية تحتوي على الصورة و ProgressRing
    icon_container = Stack(
        [
            refresh_icon,
            progress_ring
        ],
        width=100,
        height=100
    )
    
    def start_rotation(e):
        # إخفاء الصورة وإظهار ProgressRing
        refresh_icon.visible = False
        progress_ring.visible = True
        page.update()
        
        def update_process():
            cursor.execute(f'SELECT * FROM {username}')
            database2.remove(username)
            update.value = 'جاري تحديث معلومات'
            update.size=20
            page.update()
            
            for data in cursor.fetchall():
                data2 = {
                    'id':data[0],
                    'account':data[1],
                    'username':data[2],
                    'main':data[3],
                    'password':data[4],
                    'phone':data[5],
                    'url':data[6]
                }
                # database2.set(url,username,data2)
                database2.set(username,data[0],data2)
            
            # بعد الانتهاء، إعادة الصورة وإخفاء ProgressRing
            page.run_thread(lambda: finish_update())
        
        Thread(target=update_process, daemon=True).start()
    
    def start_rotation2(e):
        # إخفاء الصورة وإظهار ProgressRing
        refresh_icon.visible = False
        progress_ring.visible = True
        page.update()
        
        def update_process():
            update.value = 'جاري  احضار المعلومات'
            update.size=20
            page.update()
            data = database2.get(username)['data']

            
            for i in data:
                values = [
	data.get(i).get('id'),
	data.get(i).get('account'),
	data.get(i).get('username'),
	data.get(i).get('mail'),
	data.get(i).get('password'),
	data.get(i).get('phone'),
	data.get(i).get('url')]
                cursor.execute(f'INSERT INTO {username}(id, account, username, mail, password, phone, url) VALUES(?,?,?,?,?,?,?)',values)
            connect.commit()
            
            # بعد الانتهاء، إعادة الصورة وإخفاء ProgressRing
            page.run_thread(lambda: finish_update())
        
        Thread(target=update_process, daemon=True).start()
    
    def finish_update():
        refresh_icon.visible = True
        progress_ring.visible = False
        page.update()
        update.value = 'تم تحديث معلومات بنجاح'
        update.size=20
        page.update()
    
    page.clean()
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.vertical_alignment = MainAxisAlignment.START
    update = Text('اضغط على الزر ادناه لتحديث المعلومات تلقائية\nملاحطة: يجب ان يكون لديك أنترنت من اجل التحديث',
             size=12,
             color=Colors.BLUE,
             weight=FontWeight.BOLD,
             rtl=True,
             height=40
             )
    page.add(
        Container(height=20),
        icon_container,
        Container(height=5),
        Text('واجهة تحديث المعلومات التلقائية',
             size=18,
             color=Colors.BLUE,
             weight=FontWeight.BOLD,
             rtl=True,
             height=40
             ),
        Text(''),
        Container(height=50),
        update,
        Container(height=70),
        ElevatedButton('تحديث المعلومات على السيرفر', on_click=start_rotation),
        ElevatedButton('احضار معلوماتي من سيرفر', on_click=start_rotation2)
    )
    page.update()

def navigate_to_create_account(page: Page):
    splash(page)
    page.clean()
    create_an_account(page)

def navigate_to_update_data_user(page: Page, username):
    splash(page)
    page.clean()
    update_data_user_page(page, username=username)

def navigate_to_forgot_password(page: Page):
    page.appbar = None
    splash(page)
    page.clean()
    forgot_password(page)

def navigate_to_add_data(page:Page,username):
    splash(page)
    page.clean()
    add_data(page,username)

def navigate_to_generate_password(page:Page):
    splash(page)
    page.clean()
    generate_password(page)

def navigate_to_app(page: Page,username):
    
    page.clean()
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.vertical_alignment = MainAxisAlignment.CENTER
    
    page.add(Text('...جاري التحميل',
                  color=Colors.BLUE,
                  size=18,
                  weight=FontWeight.BOLD),
                 Text(''),
                 ProgressRing(width=50,
                 height=50,
                 color=Colors.BLUE))
    
    page.update()
    json =  collect_data(username)
    page.clean()
    myapp(page,username, json)

def navigate_to_my_data(page: Page,username):
    splash(page)
    page.clean()
    my_account(page,username)

def navigate_to_about_us(page: Page, username):
    splash(page)
    page.clean()
    about_us(page, username)

def navigate_to_contact(page: Page):
    splash(page)
    page.clean()
    contact_with_me(page)

# دالة احضار المعلومات من قواعد البيانات
def collect_data(username):
    try:
        if database2.get('work')['data'] == 'yes':
            data = database2.get(username)['data']
            ddata = []
            if data != None:
                for i in data.keys():
                    b = data[i]
                    ddata.append([b['id'],b['account'],b['username'],b['mail'],b['password'],b['phone'],b['url']])
                return ddata
            else:
                raise
        else:
            raise
    except:
        connect = sql.connect('data.db', check_same_thread=False)
        cursor = connect.cursor()
        data = cursor.execute('SELECT * FROM '+username).fetchall()
        cursor.close()
        connect.close()
        return data

# دالة حذف بيانات
def delete_data(uid,username):
    connect = sql.connect('data.db',
    check_same_thread=False)
    cursor = connect.cursor()
    cursor.execute(f'DELETE FROM {username} where id="{uid}"')
    connect.commit()
    cursor.close()
    connect.close()
    try:
        # database2.remove(username+'\\'+uid)
        print(uid)
        print(database2.remove(f'{username}/{uid}'))
    except:
        return {'message':'حدث خطأ اثناء الحذف جرب تحديث المعلومات من صفحة تحديث المعلومات'}
    return {'message':'تم الحذف'}


# صفحة تواصل معي
def contact_with_me(page: Page):
    page.title = "Contact Me"
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.window.width = 370
    page.window.height = 630
    page.theme_mode = ThemeMode.DARK
    # Create the UI elements
    title = Text("Contact Me", size=30, weight=FontWeight.W_500, color=Colors.BLUE)
    telegram_button = ElevatedButton(
        text="Telegram",
        on_click=lambda _: page.launch_url("https://t.me/lw_w7"),
        icon=Icons.TELEGRAM,
        color=Colors.BLUE,
        icon_color=Colors.BLUE
    )
    youtube_button = ElevatedButton(
        text="YouTube",
        on_click=lambda _: page.launch_url("https://www.youtube.com/@lw_w3"),
        icon=Icons.VIDEO_LIBRARY,
        color=Colors.BLUE,
        icon_color=Colors.BLUE
    )
    instagram_button = ElevatedButton(
        text="Instagram",
        on_click=lambda _: page.launch_url("https://www.instagram.com/lw__w6"),
        icon=Icons.CAMERA_ALT,
        color=Colors.BLUE,
        icon_color=Colors.BLUE
    )
    telegram_channel_button = ElevatedButton(
        text="Telegram Channel",
        on_click=lambda _: page.launch_url("https://t.me/LWTF1"),
        icon=Icons.CHAT_BUBBLE_OUTLINE,
        color=Colors.BLUE,
        icon_color=Colors.BLUE
    )
    # Add elements to the page
    page.add(
        title,
        Column(
            [
                telegram_button,
                youtube_button,
                instagram_button,
                telegram_channel_button,
            ],
            spacing=20,
            alignment=MainAxisAlignment.CENTER,
        ),
    )

# صفحة معلومات حسابي
def my_account(page:Page, username):
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 370
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.scroll = True
    old_password_ref = Ref[Text]()
    new_password_ref = Ref[Text]()
    re_new_password_ref = Ref[Text]()
    message_ref = Ref[Text]()

    def update_password(username):
        connect = sql.connect('data.db',
                            check_same_thread=False)
        cur = connect.cursor()
        old_password = cur.execute(f'SELECT password FROM users WHERE username="{username}"').fetchone()[0]
        if re_new_password_ref.current.value != new_password_ref.current.value:
            cur.close()
            connect.close()
            message_ref.current.value = 'كلمة المرور التي ادخلتها غير متطابقة'
            message_ref.current.color = Colors.RED

        elif old_password == old_password_ref.current.value:
            cur.execute(f'UPDATE users SET password=? WHERE username=?',(hashlib.md5(new_password_ref.current.value.encode('utf-8')).hexdigest(),username))
            connect.commit()
            cur.close()
            connect.close()
            message_ref.current.value = 'تم تحديث كلمة المرور بنجاح'
            message_ref.current.color = Colors.GREEN
        else:
            cur.close()
            connect.close()
            message_ref.current.value = 'كلمة المرور التي ادخلتها غير صحيحة'
            message_ref.current.color = Colors.RED
        page.update()
    connect = sql.connect('data.db',
                          check_same_thread=False)
    cursor = connect.cursor()
    data = cursor.execute(f'SELECT * FROM {username}').fetchall()
    ud = cursor.execute('SELECT * FROM users WHERE username="{0}"'.format(username)).fetchone()
    
    the_list = ListView(expand=True,
                        padding=20,
                        spacing=10,
                        width=370)
    til = ListTile(width=370,
        title=Text('معلوماتك في ابرنامج',
                   color=Colors.AMBER,
                   size=20,
                   text_align=TextAlign.CENTER,
                   width=100),
        subtitle=Column(controls=[
                Row(controls=[
                    Text(len(data), text_align=TextAlign.RIGHT,
                   width=100,
                   size=16),
                    Text(' :عدد حساباتك', text_align=TextAlign.RIGHT,
                   width=100,
                   size=16)
                ]),
                Row(controls=[
                    Text(ud[0], text_align=TextAlign.RIGHT,
                   width=100,
                   size=16),
                    Text(' :يوزرك', text_align=TextAlign.RIGHT,
                    width=100,
                    size=16)
                ]),
                Row(controls=[
                    Text(ud[2], text_align=TextAlign.RIGHT,
                    width=100,
                    size=16),
                    Text(' :يميلك الشخصي', text_align=TextAlign.RIGHT,
                    width=100,
                    size=16)
                ])
            ],
            alignment=MainAxisAlignment.END)
        )
    the_list.controls.append(til)
    old_password = TextField(label='كلمة السر الحالية',
                         width=326,
                         ref=old_password_ref)
    passwords = Row(controls=[
        TextField(label='كلمة المرور الجديدة',
                  width=162,
                  ref=new_password_ref),
        TextField(label='اعد كتابة كلمة المرور',
                  width=162,
                  ref=re_new_password_ref)
    ],
    width=326)
    save_new_data = FilledButton('حفظ كلمة السر الجديدة',
                                 icon=Icons.SAVE,
                                 on_click=lambda e:update_password(ud[0]))
    message = Text('',
                    ref=message_ref)
    page.add(the_list,
             old_password,
             passwords,
             message,
             save_new_data)
    page.update()

# صفحة من نحن
def about_us(page:Page, username):
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 250
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    view = ListView(expand=True,
                    padding=20,
                    spacing=20,
                    width=370)
    til = ListTile(title=Text('من نحن',
                              size=20,
                              text_align=TextAlign.CENTER,
                              width=370,
                              color=Colors.AMBER),
                    subtitle=Column(controls=[
                            Text(f'''تعرّف على تطبيق Scwe Safe - أداة بسيطة لإدارة كلمات المرور!

مرحبًا {username}،

أنا محمد، مؤسس تطبيق Scwe Safe، وأريد أشاركك بأداة بسيطة وسهلة تساعدك في تنظيم كلمات المرور الخاصة بك. في عالم مليء بالحسابات والمنصات المختلفة، تذكر كل كلمة مرور قد يكون أمرًا مزعجًا ومعقدًا.

تطبيق Scwe Safe صممناه علشان نوفر لك طريقة سهلة لتخزين كلمات المرور الخاصة بك في مكان واحد. مع Scwe Safe، راح تقدر:

- تنظيم كلمات المرور: حفظ كل كلمات المرور الخاصة بك في مكان واحد، علشان ما تضطر تتذكرها كلها.
- إنشاء كلمات مرور قوية: التطبيق يقدر يساعدك في إنشاء كلمات مرور آمنة وفريدة لكل حساب.
- الوصول السريع: تقدر توصل لكلمات المرور الخاصة بك بسرعة وسهولة من خلال التطبيق.

هدفنا في Scwe Safe هو تبسيط إدارة كلمات المرور وجعلها أقل تعقيدًا. سواء كنت شخصًا عاديًا أو محترفًا، التطبيق راح يساعدك تنسّق حياتك الرقمية بسهولة.

إذا كان عندك أي أسئلة أو تحتاج مساعدة، ما تتردد تواصل معنا عن طريق الذهاب الى صفحة تواصل معي وتواصل معي

شكرًا لوقتك، ونتمنى تشوف فائدة في Scwe Safe!

مع أطيب التحيات،  
محمد  
مؤسس Scwe Safe''',
                            size=16,
                            color=Colors.WHITE,
                            text_align=TextAlign.RIGHT,
                            rtl=True)
                        ])
                    ,
                    bgcolor='#134f68',
                    shape=RoundedRectangleBorder(20))
    view.controls.append(til)
    page.add(view)
    page.update()

# صفحة انشاء كلمة مرور قوية
def generate_password(page: Page):
    page.title = "إنشاء كلمة مرور - Scwe Safe"
    page.window.width = 370
    page.window.height = 630
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.bgcolor = "#121212"  # خلفية داكنة
    page.padding = 50
    # عناصر الواجهة
    title = Text("إنشاء كلمة مرور قوية",
    size=24,
    color="#FFFFFF")  # نص أبيض
    length_input = TextField(
        label="طول كلمة المرور",
        value="12",
        width=300,
        text_align=TextAlign.RIGHT,
        color="#FFFFFF",  # نص أبيض
        bgcolor="#333333",  # خلفية داكنة
    )
    uppercase_check = Checkbox(label="أحرف كبيرة (A-Z)",
    value=True,
    fill_color="#BB86FC")  # لون أرجواني
    lowercase_check = Checkbox(label="أحرف صغيرة (a-z)",
    value=True,
    fill_color="#BB86FC")
    numbers_check = Checkbox(label="أرقام (0-9)",
    value=True,
    fill_color="#BB86FC")
    symbols_check = Checkbox(label="رموز خاصة (!@#$%^&*)",
    value=True,
    fill_color="#BB86FC")
    result = Text(color="#FFFFFF",
                           weight="bold",
                           selectable=True,
                           text_align=TextAlign.CENTER,
                           width=370)  # نص أبيض

    def generate_password(e):
        length = int(length_input.value)
        uppercase = uppercase_check.value
        lowercase = lowercase_check.value
        numbers = numbers_check.value
        symbols = symbols_check.value
        chars = ""
        if uppercase:
            chars += string.ascii_uppercase
        if lowercase:
            chars += string.ascii_lowercase
        if numbers:
            chars += string.digits
        if symbols:
            chars += "!@#$%^&*()_+[]{}|;:,.<>?"
        if not chars:
            result.value = "الرجاء اختيار خيار واحد على الأقل!"
            page.update()
            return
        password = ''.join(random.choice(chars) for _ in range(length))
        result.value = f"{password}"
        page.update()
    generate_button = ElevatedButton(
        "إنشاء كلمة مرور",
        on_click=generate_password,
        bgcolor="#BB86FC",  # لون أرجواني
        color="#000000",  # نص أسود
    )

    # إضافة العناصر إلى الصفحة
    page.add(
        Column(
            [
                title,
                length_input,
                uppercase_check,
                lowercase_check,
                numbers_check,
                symbols_check,
                generate_button,
                result
            ],
            alignment=MainAxisAlignment.CENTER,
            spacing=20,
        )
    )

# دالة انشاء رمز التحقق
def generate_code():
    lowercase = string.ascii_lowercase
    uppercase = string.ascii_uppercase
    digits = string.digits
    symbols = "!@#$%^&*()_+-=[]{}|;:,.?"
    all_chars = lowercase + uppercase + digits + symbols
    while True:
        ransom_string = ''.join(random.choice(all_chars) for _ in range(20))
        has_lower = any(c in lowercase for c in ransom_string)
        has_upper = any(c in uppercase for c in ransom_string)
        has_digit = any(c in digits for c in ransom_string)
        has_symbol = any(c in symbols for c in ransom_string)
        if has_lower and has_upper and has_digit and has_symbol:
            return ransom_string
        
# دالة ارسالة رمز التحقق
def send_mail(reverser,code):
    try:
        con = sql.connect('data.db',check_same_thread=False)
        cur = con.cursor()
        username = cur.execute('SELECT username FROM users WHERE mail=?',(reverser,)).fetchone()[0]
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        email_sender = 'pr.mohammed.hamza@gmail.com'
        email_password = 'werc ztfh kakv cmkf'
        email_receiver = reverser
        message = MIMEMultipart()
        message["From"] = email_sender
        message["To"] = email_receiver
        message["Subject"] = 'إعادة تعيين كلمة المرور'
        body = '''<!DOCTYPE html>
    <html dir="rtl" lang="ar">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>إعادة تعيين كلمة المرور</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }
            .header {
                background-color: #f8f9fa;
                padding: 20px;
                text-align: center;
                border-bottom: 1px solid #e9ecef;
            }
            .logo {
                max-width: 150px;
                height: auto;
            }
            .content {
                padding: 20px;
                background-color: #ffffff;
            }
            .code {
                font-size: 24px;
                font-weight: bold;
                text-align: center;
                letter-spacing: 3px;
                margin: 20px 0;
                padding: 15px;
                background-color: #f8f9fa;
                border-radius: 5px;
                direction: ltr;
                display: inline-block;
            }
            .footer {
                margin-top: 20px;
                padding: 15px;
                text-align: center;
                font-size: 12px;
                color: #6c757d;
                border-top: 1px solid #e9ecef;
            }
            .button {
                display: inline-block;
                padding: 10px 20px;
                background-color: #007bff;
                color: #ffffff !important;
                text-decoration: none;
                border-radius: 5px;
                margin: 15px 0;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <img src="https://b.top4top.io/p_35747d6zt0.png" alt="شعار التطبيق" class="logo">
            <h2>إعادة تعيين كلمة المرور</h2>
        </div>
        
        <div class="content">
            <p>مرحباً <strong>'''+username+'''</strong>,</p>
            
            <p>Scwe Safe لقد تلقينا طلباً لإعادة تعيين كلمة المرور لحسابك في.</p>
            
            <p>يرجى استخدام رمز التحقق التالي لإكمال العملية:</p>
            
            <div class="code">'''+code+'''</div>
            
            <p>إذا لم تطلب إعادة تعيين كلمة المرور، يرجى تجاهل هذه الرسالة أو <a href="https://t.me/lw_w7">الاتصال بنا</a>.</p>
            
            <p>مع خالص التقدير،<br>فريق Scwe</p>
        </div>
        
        <div class="footer">
            <p>©2025 Scwe safe. جميع الحقوق محفوظة.</p>
            <p>إذا واجهتك أي مشكلة، لا تتردد في <a href="https://t.me/lw_w7">الاتصال بفريق الدعم</a>.</p>
            <p>Scwe Team</p>
        </div>
    </body>
    </html>'''
        message.attach(MIMEText(body, "html"))
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(email_sender, email_password)
            server.sendmail(email_sender, email_receiver, message.as_string())
        cur.close()
        con.close()
    except Exception as e:print(e)

# صفحة اعادة تعين كلمة المرور
def forgot_password(page:Page):
    page.title = "Forget My Password!"
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.window.width = 370
    page.window.height = 630
    page.theme_mode = ThemeMode.DARK
    password_ref = Ref[Text]()
    repassword_ref = Ref[Text]()
    error_message_ref = Ref[Text]()
    def change_password(e):
        password = password_ref.current.value
        repassword = repassword_ref.current.value
        if password != repassword:
            error_message_ref.current.value = 'كلمة المرور غير متطابقة الرجاء اعادة المحاولة '
        elif len(password) < 7:
            error_message_ref.current.color = Colors.RED
            error_message_ref.current.value = 'كلمة المرور التي ادخلتها قصيرة جدا اقل عدد مطلوب 8 حروف'
        else:
            new = hashlib.md5(password.encode('utf-8')).hexdigest()
            con = sql.connect('data.db',check_same_thread=False)
            cur = con.cursor()
            cur.execute('UPDATE users SET password=? WHERE mail=?',(new,mail_ref.current.value))
            database2.change_password_by_email(mail_ref.current.value, new)
            con.commit()
            cur.close()
            con.close()
            error_message_ref.current.color = Colors.GREEN
            error_message_ref.current.value = 'تم اعادة تعين كلمة المرور بنجاح'
        page.update()
        

    def reset_password():
        page.clean()
        page.add(Image('assets\\forgot.png',
                   width=100,
                   height=100),
                   Text('اعادة تعين كلمة المرور'))

        page.add(
            Text(''),
            Text(''),
            TextField(label='كلمة المرور',
                      password=True,
                      can_reveal_password=True,
                      ref=password_ref,
                      width=200),
            TextField(label='اعادة كتابة كلمة المرور',
                      password=True,
                      can_reveal_password=True,
                      ref=repassword_ref,
                      width=200),
            Text(''),
            FilledButton('اعادة تعين كلمة المرور',
                      bgcolor=Colors.AMBER,
                      color=Colors.BLACK,
                      width=250,
                      on_click=change_password),
            Text('',ref=error_message_ref),
            TextButton('صفحة تسجيل الدخول',
                       on_click=lambda e:navigate_to_login(page))

        )
        
    def click_send(e):
        global code
        recovery_code.visible = True
        check_code_button.visible = True
        send_code.visible = False
        resend_code.visible = True
        code = generate_code()
        mail_resever = mail_ref.current.value
        send = Thread(target=send_mail,args=(mail_resever,code,))
        send.start()
        send.join()
        page.update()
    
    def check_code(e):
        if code == recovery_code_ref.current.value:
            reset_password()
        else:
            error_message_ref.current.value = 'رمز الأسترداد خطأ'
            error_message_ref.current.color = Colors.RED
            error_message_ref.current.visible = True
            resend_code.visible = True
            page.update()


    resend_code = TextButton('اعادة_ارسال_رمز_التحقق',
                             on_click=click_send,
                             visible=False,
                             style=ButtonStyle(
                                 color=Colors.BLUE
                             ))
    page.add(Image('assets\\forgot.png',
                   width=100,
                   height=100))
    mail_ref = Ref[Text]()
    recovery_code_ref = Ref[Text]()
    mail = TextField(label='بريد السترداد',
                     rtl=False,
                     width=300,
                     ref=mail_ref)
    recovery_code = TextField(label='رمز الأسترداد',
                     rtl=False,
                     width=300,
                     ref=recovery_code_ref,
                     visible=False)
    send_code = FilledButton('ارسل رمز التحقق',
                             color=Colors.BLACK,
                             bgcolor=Colors.AMBER,
                             width=200,
                             on_click=click_send)
    check_code_button = FilledButton('تحقق',
                             color=Colors.BLACK,
                             bgcolor=Colors.AMBER,
                             width=200,
                             visible=False,
                             on_click=check_code)
    page.add(Text(''),
             mail,
             Text(''),
             Text(''),
             recovery_code,
             Text(''),
             Text('', ref=error_message_ref),
             send_code,
             check_code_button,
             resend_code)
    
    page.update()

# الصفحة الرئيسية
def myapp(page: Page,username, json):
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 250
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    page.scroll = True
    items = [PopupMenuItem('الصفحة الرئيسية', on_click=lambda e:navigate_to_app(page,username)),
            PopupMenuItem('أضافة بيانات جديدة',on_click=lambda e:navigate_to_add_data(page,username)),
            PopupMenuItem('حسابي',on_click=lambda e:navigate_to_my_data(page,username)),
            PopupMenuItem('تواصل معي',on_click=lambda e:navigate_to_contact(page)),
            PopupMenuItem('انشاء كلمة سر قوية',on_click=lambda e:navigate_to_generate_password(page)),
            PopupMenuItem('من نحن', on_click=lambda e:navigate_to_about_us(page, username)),
            PopupMenuItem('تسجيل الخروج',on_click=lambda e:navigate_to_login(page))
            ]
    if database2.get('work')['data'] == 'yes':
        items.insert(2,PopupMenuItem('تحديث المعلومات',on_click=lambda e:navigate_to_update_data_user(page, username)))
    
    page.appbar=AppBar(title=Text('برنامج ادارة الحسابات',
                                  color=Colors.WHITE),
                                  shadow_color=Colors.BLUE_ACCENT,
                       center_title=True,
                       bgcolor='#134f68',
                       actions=[
                           PopupMenuButton(items=items,
                           icon_color=Colors.BLACK)
                       ]
    )
    # القائمة لعرض العناصر
    passwords = ListView(expand=True, spacing=10, padding=20)
    # دالة لحذف عنصر من القائمة
    def delete_item(item_id):
        # إزالة العنصر من القائمة بناءً على id
        passwords.controls = [tile for tile in passwords.controls if tile.key != item_id]
        delete_data(item_id,username)
        page.update()  # تحديث الصفحة
    # إضافة عناصر JSON إلى 
    for data in json:
        tile = ListTile(
            bgcolor='#134f68',
            shape=RoundedRectangleBorder(radius=20),
            key=data[0],  # استخدام id كـ key للعنصر
            title=Text(data[1], text_align=TextAlign.RIGHT),  # العنوان من اليمين
            subtitle=Column(
    controls=[
        Row(
            controls=[
                Text("يوزر: "),
                Text(
                    f"{decrypt(data[2]).decode('utf-8')}",
                    selectable=True,
                    no_wrap=False,
                    max_lines=None,
                    expand=True,
                    width=250
                )
            ],
            expand=True
        ),
        Row(
            controls=[
                Text("الأيميل: "),
                Text(
                    f"{decrypt(data[3]).decode('utf-8')}",
                    selectable=True,
                    no_wrap=False,
                    max_lines=None,
                    expand=True,
                    width=250
                )
            ],
            expand=True
        ),
        Row(
            controls=[
                Text("الرمز: "),
                Text(
                    f"{decrypt(data[4]).decode('utf-8')}",
                    selectable=True,
                    no_wrap=False,
                    max_lines=None,
                    expand=True,
                    width=250
                )
            ],
            expand=True
        ),
        Row(
            controls=[
                Text("الرقم: "),
                Text(
                    f"{decrypt(data[5]).decode('utf-8')}",
                    selectable=True,
                    no_wrap=False,
                    max_lines=None,
                    expand=True,
                    width=250
                )
            ],
            expand=True
        ),
        Row(
            controls=[
                Text("الموقع: "),
                Text(
                    f"{decrypt(data[6]).decode('utf-8')}",
                    selectable=True,
                    no_wrap=False,
                    max_lines=None,
                    expand=True,
                    width=250
                )
            ],
            expand=True
        )
    ],
    spacing=5,  # المسافة بين الأسطر
    rtl=True
)
,
            trailing=IconButton(
                icon=Icons.DELETE,
                on_click=lambda e, item_id=data[0]: delete_item(item_id),  # ربط زر الحذف بالدالة
            ),
        )
        passwords.controls.append(tile)
    page.add(passwords)
    page.update()

# صفحة اضافة بيانات للحسابات
def add_data(page: Page,account_name):
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 250
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    name_ref = Ref[Text]()
    username_ref = Ref[Text]()
    mail_ref = Ref[Text]()
    password_ref = Ref[Text]()
    phone_ref = Ref[Text]()
    url_ref = Ref[Text]()
    message_ref = Ref[Text]()
    def add_data():
        connect = sql.connect('data.db',
                              check_same_thread=False)
        cursor = connect.cursor()
        idd = str(uuid.uuid4())
        data = {
'table':account_name,
'id':str(idd),
'account':name_ref.current.value,
'username':encrypt(username_ref.current.value),
'mail':encrypt(mail_ref.current.value),
'password':encrypt(password_ref.current.value),
'phone':encrypt(phone_ref.current.value),
'url':encrypt(url_ref.current.value)
}
        
        cursor.execute(f'INSERT INTO {account_name} VALUES(?,?,?,?,?,?,?)',(str(idd),
                name_ref.current.value,
                encrypt(username_ref.current.value),
                encrypt(mail_ref.current.value),
                encrypt(password_ref.current.value),
                encrypt(phone_ref.current.value),
                encrypt(url_ref.current.value)))
        try:
            # database.child(account_name).child(idd).set(data)
            if database2.get('work')['data'] == 'yes':
                database2.set(f'{account_name}',idd,data)
            # database2.set()
        except:
            pass
        connect.commit()
        cursor.close()
        name_ref.current.value = ''
        username_ref.current.value = ''
        mail_ref.current.value = ''
        password_ref.current.value = ''
        phone_ref.current.value = ''
        url_ref.current.value = ''
        message_ref.current.value = 'تم اضافة المعلومات بنجاح'
        page.update()
    title = Text('اضف معلومات الأن',
                font_family='Sakkal Majalla',
                size=35,
                color=Colors.BLUE_300,
                tooltip='سبحان الله وبحمده سبحان الله العظيم')
    name = TextField(label='اسم الحساب',
                         ref=name_ref)
    username = TextField(label='اسم المستخدم',
                         ref=username_ref)
    mail = TextField(label='الأيميل',
                     ref=mail_ref)
    password = TextField(label='كلمة المرور',
                         ref=password_ref)
    phone = TextField(label='رقم الهاتف',
                      ref=phone_ref)
    site = TextField(label='الموقع',
                     ref=url_ref)
    save_data = FilledButton('حفظ المعلومات',
                             icon=Icons.SAVE,
                             bgcolor=Colors.AMBER,
                             color=Colors.BLACK,
                             on_click=lambda e:add_data())
    message = Text('',
                   color=Colors.GREEN,
                   ref=message_ref)
    page.add(title,
             Text(' '),
             name,
             username,
             mail,
             password,
             phone,
             site,
             message,
             save_data)
    page.update()

# صفحة تسجيل الدخول
def main(page: Page):
    create_table()
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 250
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    username_ref = Ref[TextField]()
    password_ref = Ref[TextField]()
    error_message_ref = Ref[Text]()
    def check(data):
        try:
            connect = sql.connect('data.db',check_same_thread=False)
            cursor = connect.cursor()
            username,password = data
            data2 = cursor.execute(f'SELECT * FROM users WHERE username="{username}"').fetchone()
            try:
                # data = database.child('users').get().val()[username]
                data = database2.get(f'users/{username}')['data']
                if data == None:
                    raise
            except:
                data = {'password':'padwu fynpqaevtnycoweitmuofsiertgjuse;itgun','username':'piomuRCFLOIAJNT OYQ 8Q'}
            if hashlib.md5(password.encode('utf-8')).hexdigest()==data['password'] and data['username'] == username:
                # data_user = database.child('users').child(username).get().val()
                data_user = database2.get(f'users/{username}')['data']
                cursor.execute(f'REPLACE INTO users(username, password, mail, date) VALUES(?,?,?,?)',(data_user.get('username'),data_user.get('password'),data_user.get('mail'),data_user.get('date')))
                cursor.execute(f'''CREATE TABLE IF NOT EXISTS {username}(
	"id"	TEXT,
	"account"	TEXT,
	"username"	TEXT,
	"mail"	TEXT,
	"password"	TEXT,
	"phone"	TEXT,
	"url"	TEXT
);''')
                connect.commit()
                error_message_ref.current.value = 'تم تسجيل الدخول'
                error_message_ref.current.color = Colors.GREEN
                page.update()
                navigate_to_app(page,username)
            elif username == data2[0] and hashlib.md5(password.encode('utf-8')).hexdigest() == data2[1]:
                # database.child('users').child(username).set({'password':hashlib.md5(password.encode('utf-8')).hexdigest(),"username":username})
                error_message_ref.current.value = 'تم تسجيل الدخول'
                error_message_ref.current.color = Colors.GREEN
                page.update()
                navigate_to_app(page,username)
            else:
                error_message_ref.current.value = 'اسم المستخدم او كلمة المرور غير صحيح'
                error_message_ref.current.color = Colors.RED
                Forgot.visible = not check_server()
                page.update()
        except TypeError as e:
            error_message_ref.current.value = 'اسم المستخدم او كلمة المرور غير صحيح'
            error_message_ref.current.color = Colors.RED
            Forgot.visible = not check_server()
            page.update()
        except KeyError:
            error_message_ref.current.value = 'اسم المستخدم او كلمة المرور غير صحيح'
            error_message_ref.current.color = Colors.RED
            Forgot.visible = not check_server()
            page.update()

    title = Text('لوحة تسجيل الدخول',
                 color=Colors.BLUE_ACCENT,
                 size=35,
                 text_align='Center',
                 font_family='Sakkal Majalla',
                 width=330,
                 height=50,
                 rtl=True,
                 tooltip='تم برمجة هذه التطبيق لأدارة كلمات مبرورك بسهولة. من قبل المبرمج محمد العراقي')
    # print(os.path.exists('assets/logo.png'))
    logo = Image(src=f'assets/logo.png',
                 width=100,
                 height=150)
    Username = TextField(label='اسم المستخدم',
                         width=250,
                         tooltip='اسم المستخدم الذي استخدمته لأنشاء حسابك',
                         icon=Icons.PEOPLE,
                         ref=username_ref)
    Password = TextField(label='كلمة المرور',
                         width=250,
                         password=True,
                         tooltip='كلمة مرور حسابك',
                         icon=Icons.PASSWORD,
                         can_reveal_password=True,
                         ref=password_ref)
    Login = ElevatedButton('تسجيل الدخول',
                           icon=Icons.LOGIN,
                           bgcolor=Colors.AMBER,
                           color=Colors.BLACK,
                           icon_color=Colors.BLACK,
                           width=150,
                           height=30,
                           on_click=lambda e:check((username_ref.current.value,password_ref.current.value)))
    Create = TextButton('انشاء حساب',
                        icon=Icons.ACCOUNT_BOX,
                        on_click=lambda e: navigate_to_create_account(page),
                        visible=not check_server())
    Forgot = TextButton('اعادة تعين كلمة المرور',
                        on_click=lambda e: navigate_to_forgot_password(page),
                        visible=False)
    error_message = Text('',ref=error_message_ref)
    page.add(title,
             Text(''),
             logo,
             Username,
             Password,
             error_message,
             Login,
             Create,
             Forgot)
    page.update()

# صفحة انشاء حساب
def create_an_account(page: Page):
    page.theme_mode = ThemeMode.DARK
    page.window.width = 370
    page.window.height = 630
    page.window.top = 0
    page.window.left = 0
    page.window.min_width = 250
    page.vertical_alignment = MainAxisAlignment.CENTER
    page.horizontal_alignment = CrossAxisAlignment.CENTER
    error_message_ref = Ref[Text]()
    username_ref = Ref[Text]()
    mail_ref = Ref[Text]()
    password_ref = Ref[Text]()
    repassword_ref = Ref[Text]()
    title = Text('انشئ حسابك الأن',
                font_family='Sakkal Majalla',
                size=35,
                color=Colors.BLUE_300,
                tooltip='سبحان الله وبحمده سبحان الله العظيم')
    logo = Image('assets/add.png',
                 width=100,
                 height=100)
    username = TextField(label='اسم المستخدم',
                tooltip='اسم المستخدم الخاص فيك',
                icon=Icons.PEOPLE,
                width=300,
                ref=username_ref)
    mail = TextField(label='الأيميل',
                tooltip='يميلك الشخصي من اجل اعادة تعين كلمة المرور في حال نسيتها',
                icon=Icons.MAIL,
                width=300,
                ref=mail_ref,
                visible=False)
    password = TextField(label='كلمة السر',
                tooltip='كلمة المرور الخاص فيك',
                password=True,
                can_reveal_password=True,
                width=160,
                visible=False,
                ref=password_ref)
    repassword = TextField(label='اعادة كتابة كلمة السر',tooltip='اهد كتابة كلمة المرور',
                password=True,
                can_reveal_password=True,
                visible=False,
                width=160,
                ref=repassword_ref)
    row = Row(width=370,
              height=100,
              scroll='always',wrap=False)
    
    row.controls.append(password)
    row.controls.append(repassword)
    error_message = Text(color=Colors.RED, size=14, ref=error_message_ref,rtl=True)
        # إرسال الطلب إلى الـ API
    def new_account(username,password):
        
        if any([username.upper() in SQL_BLACKLIST, password.upper() in SQL_BLACKLIST, mail_ref.current.value.upper() in SQL_BLACKLIST]):
            return ['عفواً ولكن تم اكتشاف اوامر SQL',Colors.RED_ACCENT]
        ss = database2.get('users')['data']
        if ss == None:
            ss = []
        
        try:
            if username in ss:
                return ['عفواً ولكن هذه الحساب محجوز',Colors.RED_ACCENT]
            connect = sql.connect('data.db',check_same_thread=False)
            cursor = connect.cursor()
            cursor.execute(f'CREATE TABLE {username}(id TEXT, account TEXT, username TEXT, mail TEXT,password TEXT,phone TEXT, url TEXT)')
            connect.commit()
            date = f'{datetime.now().year}/{datetime.now().month}/{datetime.now().day}'
            data = (username,password,mail_ref.current.value,date)
            cursor.execute('INSERT INTO users VALUES(?,?,?,?)', data)
            connect.commit()
            cursor.close()
            connect.close()
            data = {'username':username, 'password':password, 'mail':mail_ref.current.value, 'date':date}
            # database.child('users').child(username).set(data)
            database2.set('users',username,data=data)
            navigate_to_app(page, username)
            return ['تم انشاء حسابك بنجاح',Colors.GREEN]
        except sql.OperationalError:
            return ['عفواً ولكن هذه الحساب محجوز',Colors.RED_ACCENT]
        except:
            return ['حدث خطأ غير متوقع الرجاء اعادة المحاولة لاحقاً',Colors.RED_ACCENT]


    def on_create_click(e):
        username = username_ref.current.value
        password = password_ref.current.value
        repassword = repassword_ref.current.value
        invalid_chars = " !@#$%^&*()+=[]{}|\\:;\"'<>,.?/"
        if any(char in invalid_chars for char in username):
            error_message_ref.current.color = Colors.RED
            error_message_ref.current.value = (
                "خطأ: لا يمكن استخدام المسافات أو الرموز الخاصة التالية في اسم المستخدم:\n"
                "! @ # $ % ^ & * ( ) + = [ ] { } | \\ : ; \" ' < > , . ? /"
            )
        elif password != repassword:
            error_message_ref.current.value = 'كلمة المرور غير متطابقة الرجاء اعادة المحاولة '
        elif username == '' or username.isspace() or len(username) < 4:
            error_message_ref.current.color = Colors.RED
            error_message_ref.current.value = 'اسم المستخدم الذي ادخلته غير صحيح جرب مع اسم اخر'
        elif len(password) < 7:
            error_message_ref.current.color = Colors.RED
            error_message_ref.current.value = 'كلمة المرور التي ادخلتها قصيرة جدا اقل عدد مطلوب 8 حروف'
        else:
            da = new_account(username=username,password=hashlib.md5(password.encode('utf-8')).hexdigest())
            error_message_ref.current.color = da[1]
            error_message_ref.current.value = da[0]
        page.update()
    

    def check_username(e):
        connect = sql.connect('data.db',check_same_thread=False)
        cur = connect.cursor()
        # data = database.child('users').get().val().get(username_ref.current.value)
        data = database2.get(f'users/{username_ref.current.value}')['data']
        print(data)
        if len(username_ref.current.value) < 4:
            error_message_ref.current.value = 'اليوزر يجب ان يكون اقل شيء 4 حروف'
            error_message_ref.current.color = 'red'
        elif data != None:
            error_message_ref.current.value = 'اسم المستخدم محجوز'
            error_message_ref.current.color = 'red'

        elif data == None:
            create.visible = True
            check_usernameB.visible = False
            mail.visible = True
            error_message_ref.current.value = ''
            password.visible = True
            repassword.visible = True
            create_table()
        page.update()

    create = ElevatedButton('انشاء الحساب',
                            color=Colors.BLACK,
                            bgcolor=Colors.AMBER,
                            icon=Icons.CREATE,
                            icon_color=Colors.BLACK,
                            width=150,
                            height=30,
                            visible=False,
                            on_click=on_create_click)
    have = TextButton('لدي حساب الفعل',
                      on_click=lambda e:navigate_to_login(page))
    check_usernameB = ElevatedButton('تحقق من اسم المستخدم',
                            color=Colors.BLACK,
                            bgcolor=Colors.AMBER,
                            icon=Icons.CREATE,
                            icon_color=Colors.BLACK,
                            width=200,
                            height=30,
                            visible=True,
                            on_click=check_username)
    page.add(title,
             logo,
             Text(''),
             username,
             mail,
             row,
             error_message,
             check_usernameB,
             create,
             have)
    page.update()

# تشغيل التطبيق
if __name__ == '__main__':
    ft.app(target=start)
