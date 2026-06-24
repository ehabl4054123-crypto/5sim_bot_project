from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from database.db import add_user, get_user_balance
from keyboards.reply import get_main_menu, get_admin_menu
from core.config import ADMIN_ID, logger

# إنشاء Router عشان نقدر نربط الملف ده بالملف الرئيسي (main.py)
router = Router()

# ==========================================
# 1. الرد على أمر /start
# ==========================================
@router.message(CommandStart())
async def cmd_start(message: Message):
    """
    الدالة دي بتشتغل أول ما المستخدم يفتح البوت.
    بتسجله في الداتا بيز وبتبعتله رسالة الترحيب مع الكيبورد المناسب.
    """
    user_id = message.from_user.id
    username = message.from_user.username or "Unknown"
    
    # إضافة المستخدم لقاعدة البيانات (الدالة متبرمجة بحيث متضفهوش تاني لو موجود)
    add_user(user_id, username)
    logger.info(f"🚀 المستخدم {username} ({user_id}) قام بتشغيل البوت.")
    
    welcome_text = (
        f"أهلاً بك يا <b>{message.from_user.first_name}</b> في متجر الأرقام الموثوق! 🤖\n\n"
        "🔹 من خلال هذا البوت يمكنك شراء أرقام وهمية لتفعيل جميع برامج التواصل الاجتماعي (واتساب، تليجرام، فيسبوك.. إلخ).\n"
        "🔹 الأرقام تعمل بكفاءة ويتم استلام الكود في ثوانٍ معدودة.\n\n"
        "👇 <b>اختر من القائمة بالأسفل للبدء:</b>"
    )
    
    # التحقق هل المستخدم هو المدير؟
    if user_id == ADMIN_ID:
        keyboard = get_admin_menu()
    else:
        keyboard = get_main_menu()
        
    await message.answer(welcome_text, reply_markup=keyboard, parse_mode="HTML")

# ==========================================
# 2. الرد على زرار "حسابي (الرصيد)"
# ==========================================
@router.message(F.text == "💰 حسابي (الرصيد)")
async def show_balance(message: Message):
    """جلب وعرض الرصيد الحالي للمستخدم من قاعدة البيانات"""
    user_id = message.from_user.id
    balance = get_user_balance(user_id)
    
    text = (
        "👤 <b>معلومات حسابك:</b>\n"
        "━━━━━━━━━━━━━━\n"
        f"🆔 رقم الحساب (ID): <code>{user_id}</code>\n"
        f"💳 الرصيد الحالي: <b>{balance}</b> دولار\n"
        "━━━━━━━━━━━━━━\n\n"
        "💡 <i>لشحن رصيدك، يرجى التواصل مع الدعم الفني أو الإدارة.</i>"
    )
    await message.answer(text, parse_mode="HTML")

# ==========================================
# 3. الرد على زرار "الدعم الفني"
# ==========================================
@router.message(F.text == "📞 الدعم الفني")
async def support_menu(message: Message):
    text = (
        "🛠 <b>قسم الدعم الفني</b>\n\n"
        "إذا واجهت أي مشكلة في شراء الأرقام أو استلام الأكواد، أو كنت ترغب في شحن رصيدك، "
        "يرجى التواصل مع الإدارة عبر المعرف التالي:\n\n"
        "👉 @YourUsernameHere \n\n" # هنا هتحط يوزر التليجرام بتاعك
        "⏰ أوقات العمل: من 10 صباحاً حتى 10 مساءً."
    )
    await message.answer(text, parse_mode="HTML")

# ==========================================
# 4. الرد على زرار "سجل طلباتي" (مؤقت لحين بناء الدالة)
# ==========================================
@router.message(F.text == "📚 سجل طلباتي")
async def order_history(message: Message):
    # دي دالة مبدئية، ممكن نطورها بعدين تسحب من الداتا بيز
    await message.answer("🚧 قسم سجل الطلبات قيد التطوير حالياً. سيتم إضافته قريباً!")


