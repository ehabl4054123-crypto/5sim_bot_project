from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu() -> ReplyKeyboardMarkup:
    """
    الكيبورد الرئيسي اللي بيظهر لأي مستخدم عادي أول ما يفتح البوت.
    بيحتوي على أزرار الشراء، الرصيد، والدعم الفني.
    """
    builder = ReplyKeyboardBuilder()
    
    # إضافة الأزرار الأساسية
    builder.add(KeyboardButton(text="🛒 شراء رقم جديد"))
    builder.add(KeyboardButton(text="💰 حسابي (الرصيد)"))
    builder.add(KeyboardButton(text="📚 سجل طلباتي"))
    builder.add(KeyboardButton(text="📞 الدعم الفني"))
    
    # ترتيب الأزرار (زرار الشراء فوق لوحده، والـ 3 الباقيين تحت بعض)
    # [1] يعني زرار واحد في الصف الأول
    # [2] يعني زرارين في الصف الثاني
    # [1] يعني زرار واحد في الصف الثالث
    builder.adjust(1, 2, 1)
    
    # تفعيل خاصية resize_keyboard عشان الزراير متكونش ضخمة وتاخد نص الشاشة
    return builder.as_markup(resize_keyboard=True, input_field_placeholder="اختر من القائمة بالأسفل 👇")

def get_admin_menu() -> ReplyKeyboardMarkup:
    """
    كيبورد مخصص للمدير فقط (Admin).
    بيظهر فيه كل أزرار المستخدم العادي بالإضافة لزرار لوحة التحكم.
    """
    builder = ReplyKeyboardBuilder()
    
    builder.add(KeyboardButton(text="🛒 شراء رقم جديد"))
    builder.add(KeyboardButton(text="💰 حسابي (الرصيد)"))
    builder.add(KeyboardButton(text="👑 لوحة الإدارة")) # زرار خاص بالمدير
    builder.add(KeyboardButton(text="📚 سجل طلباتي"))
    builder.add(KeyboardButton(text="📞 الدعم الفني"))
    
    # الترتيب: الشراء (1)، الرصيد والإدارة (2)، السجل والدعم (2)
    builder.adjust(1, 2, 2)
    
    return builder.as_markup(resize_keyboard=True, input_field_placeholder="أهلاً بك يا مدير 👑")

def get_cancel_menu() -> ReplyKeyboardMarkup:
    """
    زرار إلغاء مخصص. 
    بيظهر لما البوت يطلب من المستخدم إدخال حاجة معينة (زي إدخال كود الشحن)
    وعشان لو المستخدم غير رأيه يقدر يرجع للقائمة الرئيسية.
    """
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ إلغاء والعودة"))
    
    return builder.as_markup(resize_keyboard=True)

def get_deposit_menu() -> ReplyKeyboardMarkup:
    """
    كيبورد خاص بقسم الشحن (تم تجهيزه لإضافات باينانس أو غيره مستقبلاً)
    """
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="💳 شحن رصيد"))
    builder.add(KeyboardButton(text="🏠 القائمة الرئيسية"))
    
    builder.adjust(1, 1)
    
    return builder.as_markup(resize_keyboard=True)

# رسالة توضيحية للمبرمج:
# تم استخدام ReplyKeyboardBuilder لأنه الطريقة الأفضل والأسرع في aiogram 3.x
# لتوزيع الأزرار وتجنب الأخطاء في مصفوفات الـ JSON.

