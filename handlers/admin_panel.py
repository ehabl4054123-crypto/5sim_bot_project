from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from database.db import update_balance
from core.config import ADMIN_ID, logger

router = Router()

# ==========================================
# 1. فتح لوحة الإدارة (للمدير فقط)
# ==========================================
@router.message(F.text == "👑 لوحة الإدارة", F.fromuser_id == ADMIN_ID)
async def admin_dashboard(message: Message):
    """عرض التعليمات للمدير لشحن الرصيد"""
    text = (
        "👑 <b>أهلاً بك يا مدير في لوحة التحكم!</b>\n\n"
        "لإضافة رصيد لأي مستخدم، استخدم الأمر التالي:\n"
        "<code>/add_balance [ID] [Amount]</code>\n\n"
        "مثال: لشحن 5 دولار للمستخدم رقم 123456789 اكتب:\n"
        "<code>/add_balance 123456789 5</code>"
    )
    await message.answer(text, parse_mode="HTML")

# ==========================================
# 2. أمر شحن الرصيد الفعلي
# ==========================================
@router.message(Command("add_balance"), F.from_user.id == ADMIN_ID)
async def add_user_balance(message: Message):
    """سحب الـ ID والمبلغ من رسالة المدير وإضافتهم في قاعدة البيانات"""
    # فصل الرسالة عن طريق المسافات
    args = message.text.split()
    
    if len(args) != 3:
        await message.answer("❌ صيغة خاطئة! تأكد من وجود مسافات بين الأمر والآي دي والمبلغ.", parse_mode="HTML")
        return
        
    try:
        target_user_id = int(args[1])
        amount = float(args[2])
        
        # إضافة الرصيد
        success = update_balance(target_user_id, amount, operation="add")
        
        if success:
            await message.answer(f"✅ تمت العملية!\nتمت إضافة <b>{amount}$</b> بنجاح لحساب <code>{target_user_id}</code>.", parse_mode="HTML")
            logger.info(f"👑 لوحة الإدارة: تم شحن {amount}$ للمستخدم {target_user_id}")
        else:
            await message.answer("❌ حدث خطأ أثناء التحديث! تأكد أن هذا الـ ID مسجل في البوت (قام بالضغط على /start مسبقاً).")
            
    except ValueError:
        await message.answer("❌ خطأ: الـ ID والمبلغ يجب أن تكون أرقاماً فقط.")

