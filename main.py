import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties

from core.config import BOT_TOKEN, logger
from handlers import start_menu, buy_number, admin_panel

async def main():
    """
    المايسترو: نقطة الانطلاق الرئيسية للبوت.
    """
    logger.info("⏳ جاري تهيئة البوت... الرجاء الانتظار.")
    
    # تهيئة البوت وتحديد نوع التنسيق الافتراضي ليكون HTML
    bot = Bot(
        token=BOT_TOKEN, 
        default=DefaultBotProperties(parse_mode='HTML')
    )
    
    # تهيئة موزع الرسائل (Dispatcher)
    dp = Dispatcher()
    
    # ربط مسارات الملفات بالترتيب
    dp.include_router(admin_panel.router)
    dp.include_router(start_menu.router)
    dp.include_router(buy_number.router)
    
    # مسح التحديثات المعلقة عشان البوت ميردش على رسايل قديمة دفعة واحدة
    await bot.delete_webhook(drop_pending_updates=True)
    
    # بدء تشغيل البوت فعلياً
    logger.info("✅ البوت متصل الآن ويستقبل الطلبات بنجاح!")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ حدث خطأ غير متوقع أوقف البوت: {e}")
    finally:
        # إغلاق الجلسة بأمان لتجنب تعليق التوكن
        await bot.session.close()
        logger.info("🛑 تم إيقاف البوت بأمان.")

if __name__ == "__main__":
    # تشغيل الحدث غير المتزامن (Async Loop)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nتم إيقاف التشغيل يدوياً بنجاح.")

