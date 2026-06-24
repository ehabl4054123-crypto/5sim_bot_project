import sqlite3
import os
from core.config import BASE_DIR, logger

# مسار ملف قاعدة البيانات
DB_PATH = os.path.join(BASE_DIR, "database", "bot_database.db")

def get_connection():
    """
    دالة لفتح اتصال بقاعدة البيانات.
    بتخلينا نقدر نستخدم الأوامر بسهولة ونقفل الاتصال بأمان.
    """
    conn = sqlite3.connect(DB_PATH)
    # تفعيل هذه الخاصية للوصول للأعمدة بأسمائها بدل الأرقام
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    """
    دالة لإنشاء الجداول في قاعدة البيانات لو مش موجودة.
    بتشتغل مرة واحدة أول ما البوت يشتغل.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # جدول المستخدمين
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                balance REAL DEFAULT 0.0,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول الطلبات (سجل الشراء)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                fivesim_order_id INTEGER,
                service TEXT,
                country TEXT,
                phone_number TEXT,
                price REAL,
                status TEXT DEFAULT 'PENDING',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        logger.info("✅ تم تهيئة قاعدة البيانات والجداول بنجاح.")
    except Exception as e:
        logger.error(f"❌ خطأ في تهيئة قاعدة البيانات: {e}")
    finally:
        conn.close()

def add_user(user_id: int, username: str):
    """إضافة مستخدم جديد لقاعدة البيانات إذا لم يكن موجوداً"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO users (user_id, username) VALUES (?, ?)", (user_id, username))
            conn.commit()
            logger.info(f"👤 تم إضافة مستخدم جديد: {user_id}")
    except Exception as e:
        logger.error(f"❌ خطأ في إضافة المستخدم {user_id}: {e}")
    finally:
        conn.close()

def get_user_balance(user_id: int) -> float:
    """جلب الرصيد الحالي للمستخدم"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        return result['balance'] if result else 0.0
    except Exception as e:
        logger.error(f"❌ خطأ في جلب رصيد {user_id}: {e}")
        return 0.0
    finally:
        conn.close()

def update_balance(user_id: int, amount: float, operation: str = "add") -> bool:
    """
    تحديث رصيد المستخدم (خصم أو إضافة)
    operation: 'add' للإضافة, 'deduct' للخصم
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        current_balance = get_user_balance(user_id)
        
        if operation == "deduct":
            if current_balance < amount:
                return False # الرصيد لا يكفي
            new_balance = current_balance - amount
        else:
            new_balance = current_balance + amount
            
        cursor.execute("UPDATE users SET balance = ? WHERE user_id = ?", (new_balance, user_id))
        conn.commit()
        logger.info(f"💰 تم تحديث رصيد {user_id} | العملية: {operation} | القيمة: {amount}")
        return True
    except Exception as e:
        logger.error(f"❌ خطأ في تحديث رصيد {user_id}: {e}")
        return False
    finally:
        conn.close()

def add_order(user_id: int, fivesim_order_id: int, service: str, country: str, phone: str, price: float):
    """تسجيل عملية شراء جديدة في السجل"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orders (user_id, fivesim_order_id, service, country, phone_number, price)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, fivesim_order_id, service, country, phone, price))
        conn.commit()
        logger.info(f"🛒 تم تسجيل طلب جديد للمستخدم {user_id} - رقم: {phone}")
    except Exception as e:
        logger.error(f"❌ خطأ في تسجيل الطلب: {e}")
    finally:
        conn.close()

# تشغيل التهيئة فور استدعاء الملف
init_db()

