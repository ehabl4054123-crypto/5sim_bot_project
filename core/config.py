import os
import sys
import logging
from dotenv import load_dotenv
from logging.handlers import RotatingFileHandler

# ==========================================
# 1. إعدادات مسارات المشروع (Paths)
# ==========================================
# نستخدم مسار مطلق لضمان عدم حدوث مشاكل عند التشغيل من Termux
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, '.env')

# تحميل المتغيرات من ملف .env إذا كان موجوداً
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
else:
    print("❌ خطأ: ملف .env غير موجود في المسار الرئيسي للمشروع.")

# ==========================================
# 2. جلب التوكنات ومفاتيح الـ API مع نظام حماية
# ==========================================
BOT_TOKEN = os.getenv("BOT_TOKEN")
FIVESIM_API_KEY = os.getenv("FIVESIM_API_KEY")
ADMIN_ID = os.getenv("ADMIN_ID")

# فحص صارم: لو التوكن مش موجود، البوت هيقفل فوراً مع رسالة واضحة
if not BOT_TOKEN:
    sys.exit("❌ خطأ فادح: لم يتم العثور على BOT_TOKEN. يرجى إضافته في ملف .env")

if not FIVESIM_API_KEY:
    print("⚠️ تحذير: لم يتم العثور على FIVESIM_API_KEY. عملية الشراء لن تعمل.")

# تحويل معرف المدير لرقم (Integer) وتأمين الخطأ لو تم إدخاله كحروف
try:
    ADMIN_ID = int(ADMIN_ID) if ADMIN_ID else None
except ValueError:
    sys.exit("❌ خطأ: الـ ADMIN_ID يجب أن يكون أرقاماً فقط.")

# ==========================================
# 3. روابط 5sim الثابتة (API Base URL)
# ==========================================
FIVESIM_BASE_URL = "https://5sim.net/v1"

# ==========================================
# 4. نظام الـ Logging (تسجيل الأحداث والأخطاء)
# ==========================================
# النظام ده هيطبعلك كل حركة في Termux وهيسجلها في فولدر logs

def setup_logger():
    """
    دالة لتهيئة نظام تسجيل الأحداث.
    تقوم بإنشاء مجلد logs تلقائياً وتحفظ الأخطاء في ملف.
    """
    log_dir = os.path.join(BASE_DIR, 'logs')
    # إنشاء مجلد السجلات لو مش موجود
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file = os.path.join(log_dir, 'bot_activity.log')

    # إعداد التنسيق الخاص بالرسائل (الوقت - اسم الملف - نوع الرسالة - الرسالة)
    log_formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # إعداد ملف الحفظ (بيحفظ لحد 5 ميجا وبعدين يعمل ملف جديد أوتوماتيك)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=5*1024*1024, backupCount=2, encoding='utf-8'
    )
    file_handler.setFormatter(log_formatter)

    # إعداد الشاشة (الطباعة داخل Termux)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(log_formatter)

    # تهيئة اللوجر الرئيسي
    logger = logging.getLogger()
    logger.setLevel(logging.INFO) # تقدر تخليها DEBUG لو عايز تفاصيل أكتر
    
    # التأكد من عدم تكرار طباعة الرسائل
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
    return logger

# تشغيل نظام التسجيل وإتاحته للاستخدام في باقي الملفات
logger = setup_logger()

# رسالة تأكيد إن كله تمام
logger.info("✅ تم تحميل الإعدادات بنجاح وجاهز للتشغيل!")

