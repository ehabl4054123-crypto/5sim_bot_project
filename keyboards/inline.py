from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class ServiceCB(CallbackData, prefix="srv"):
    service_name: str

class CountryCB(CallbackData, prefix="cntry"):
    country_name: str
    service_name: str

class CountryPageCB(CallbackData, prefix="cpage"):
    service_name: str
    page: int

class ActionCB(CallbackData, prefix="act"):
    action: str
    order_id: int = 0

ARABIC_COUNTRIES = {
    "egypt": "مصر 🇪🇬", "russia": "روسيا 🇷🇺", "usa": "أمريكا 🇺🇸",
    "indonesia": "إندونيسيا 🇮🇩", "brazil": "البرازيل 🇧🇷", "england": "بريطانيا 🇬🇧",
    "india": "الهند 🇮🇳", "turkey": "تركيا 🇹🇷", "saudiarabia": "السعودية 🇸🇦",
    "morocco": "المغرب 🇲🇦", "algeria": "الجزائر 🇩🇿", "iraq": "العراق 🇮🇶",
    "syria": "سوريا 🇸🇾", "yemen": "اليمن 🇾🇪", "germany": "ألمانيا 🇩🇪",
    "france": "فرنسا 🇫🇷", "spain": "إسبانيا 🇪🇸", "italy": "إيطاليا 🇮🇹",
    "china": "الصين 🇨🇳", "philippines": "الفلبين 🇵🇭", "pakistan": "باكستان 🇵🇰"
}

def get_services_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    services = {
        "واتساب 🍑": "whatsapp", "تليجرام ✈️": "telegram",
        "فيسبوك 👥": "facebook", "تيك توك 🎵": "tiktok",
        "انستجرام 📸": "instagram", "جوجل 🌐": "google"
    }
    for ar_name, en_name in services.items():
        builder.button(text=ar_name, callback_data=ServiceCB(service_name=en_name).pack())
    builder.adjust(2)
    return builder.as_markup()

def get_countries_keyboard(service: str, countries_data: dict, page: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    country_names = list(countries_data.keys())
    ITEMS_PER_PAGE = 20
    start_idx = page * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE
    current_countries = country_names[start_idx:end_idx]
    
    for country in current_countries:
        display_name = ARABIC_COUNTRIES.get(country, country.capitalize())
        
        # حساب السعر النهائي وعرضه على الزرار نفسه
        original_price = countries_data[country]['price']
        final_price = round(original_price * 1.5, 2)
        button_text = f"{display_name} | {final_price}$"
        
        builder.button(
            text=button_text, 
            callback_data=CountryCB(country_name=country, service_name=service).pack()
        )
    
    builder.adjust(2) 
    
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ السابق", callback_data=CountryPageCB(service_name=service, page=page-1).pack()))
    if end_idx < len(country_names):
        nav_buttons.append(InlineKeyboardButton(text="التالي ➡️", callback_data=CountryPageCB(service_name=service, page=page+1).pack()))
    
    if nav_buttons:
        builder.row(*nav_buttons)
        
    builder.row(InlineKeyboardButton(text="🔙 رجوع للخدمات", callback_data="back_to_services"))
    return builder.as_markup()

def confirm_buy_keyboard(country: str, service: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ تأكيد الشراء", callback_data=f"confirm_{service}_{country}")
    builder.button(text="❌ إلغاء", callback_data="cancel_buy")
    builder.adjust(1, 1)
    return builder.as_markup()

def order_control_keyboard(order_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 تحديث (جلب الكود)", callback_data=ActionCB(action="check", order_id=order_id).pack())
    builder.button(text="🚫 إلغاء الرقم", callback_data=ActionCB(action="cancel", order_id=order_id).pack())
    builder.adjust(1, 1)
    return builder.as_markup()

