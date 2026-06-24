from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from keyboards.inline import (
    get_services_keyboard, get_countries_keyboard, 
    confirm_buy_keyboard, order_control_keyboard,
    ServiceCB, CountryCB, CountryPageCB, ActionCB, ARABIC_COUNTRIES
)
from api.fivesim_api import fivesim
from database.db import get_user_balance, update_balance, add_order

router = Router()

@router.message(F.text == "🛒 شراء رقم جديد")
async def start_buying(message: Message):
    text = "📱 <b>اختر الخدمة أو البرنامج الذي تريد تفعيله:</b>"
    await message.answer(text, reply_markup=get_services_keyboard(), parse_mode="HTML")

@router.callback_query(F.data == "back_to_services")
async def back_to_services(callback: CallbackQuery):
    text = "📱 <b>اختر الخدمة أو البرنامج الذي تريد تفعيله:</b>"
    await callback.message.edit_text(text, reply_markup=get_services_keyboard(), parse_mode="HTML")

@router.callback_query(ServiceCB.filter())
async def choose_country(callback: CallbackQuery, callback_data: ServiceCB):
    service = callback_data.service_name
    await callback.message.edit_text("⏳ جاري جلب الدول والأسعار المباشرة...")
    
    countries_data = await fivesim.get_available_countries_with_prices(service)
    
    if not countries_data:
        await callback.message.edit_text(
            f"❌ نعتذر، لا توجد أي أرقام متاحة حالياً لخدمة {service.capitalize()} في أي دولة.\nيرجى المحاولة لاحقاً.",
            reply_markup=get_services_keyboard()
        )
        return

    text = f"🌐 لقد اخترت خدمة <b>{service.capitalize()}</b>\n"
    text += f"يوجد <b>{len(countries_data)}</b> دولة متاحة حالياً. الأسعار تظهر بجوار اسم الدولة:\n👇 اختر ما يناسبك:"
    
    await callback.message.edit_text(
        text, 
        reply_markup=get_countries_keyboard(service, countries_data, page=0),
        parse_mode="HTML"
    )

@router.callback_query(CountryPageCB.filter())
async def turn_page(callback: CallbackQuery, callback_data: CountryPageCB):
    service = callback_data.service_name
    page = callback_data.page
    countries_data = await fivesim.get_available_countries_with_prices(service)
    
    await callback.message.edit_reply_markup(
        reply_markup=get_countries_keyboard(service, countries_data, page=page)
    )

@router.callback_query(CountryCB.filter())
async def show_price(callback: CallbackQuery, callback_data: CountryCB):
    country = callback_data.country_name
    service = callback_data.service_name
    display_country = ARABIC_COUNTRIES.get(country, country.capitalize())
    
    await callback.message.edit_text("⏳ جاري تحضير طلب الشراء...")
    price_data = await fivesim.get_prices(country=country, product=service)
    
    if not price_data:
        await callback.message.edit_text(
            f"❌ نفدت الكمية من دولة {display_country} أثناء التصفح.\nيرجى اختيار دولة أخرى.",
            reply_markup=get_services_keyboard()
        )
        return

    final_price = round(price_data['price'] * 1.5, 2)
    
    text = (
        f"🛒 <b>تأكيد الطلب:</b>\n\n"
        f"🔹 الخدمة: <b>{service.capitalize()}</b>\n"
        f"🔹 الدولة: <b>{display_country}</b>\n"
        f"🔹 الأرقام المتاحة: <b>{price_data['count']} رقم</b>\n"
        f"💰 السعر: <b>{final_price} $</b>\n\n"
        "هل أنت متأكد من عملية الشراء؟"
    )
    
    await callback.message.edit_text(text, reply_markup=confirm_buy_keyboard(country, service), parse_mode="HTML")

@router.callback_query(F.data == "cancel_buy")
async def cancel_buy_process(callback: CallbackQuery):
    await callback.message.edit_text("🚫 تم إلغاء عملية الشراء.", reply_markup=get_services_keyboard())

@router.callback_query(F.data.startswith("confirm_"))
async def process_buy(callback: CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data.split("_")
    service = data[1]
    country = data[2]
    
    price_data = await fivesim.get_prices(country=country, product=service)
    if not price_data:
        await callback.answer("❌ الكمية نفدت أثناء التأكيد!", show_alert=True)
        return
        
    final_price = round(price_data['price'] * 1.5, 2)
    user_balance = get_user_balance(user_id)
    
    if user_balance < final_price:
        await callback.answer("❌ رصيدك الحالي لا يكفي لإتمام العملية. يرجى الشحن أولاً.", show_alert=True)
        return

    await callback.message.edit_text("⏳ جاري شراء الرقم... الرجاء الانتظار.")
    order_result = await fivesim.buy_number(country=country, product=service)
    
    if order_result:
        update_balance(user_id, final_price, operation="deduct")
        add_order(user_id, order_result['order_id'], service, country, order_result['phone'], final_price)
        
        text = (
            "✅ <b>تم شراء الرقم بنجاح!</b>\n\n"
            f"📱 الرقم: <code>{order_result['phone']}</code>\n"
            f"💰 تم خصم: <b>{final_price}$</b> من رصيدك.\n\n"
            "⏳ قم بوضع الرقم في التطبيق واطلب كود التفعيل، ثم اضغط على (تحديث)."
        )
        await callback.message.edit_text(text, reply_markup=order_control_keyboard(order_result['order_id']), parse_mode="HTML")
    else:
        await callback.message.edit_text("❌ حدث خطأ أثناء شراء الرقم من المزود. لم يتم خصم أي رصيد.")

@router.callback_query(ActionCB.filter())
async def order_action(callback: CallbackQuery, callback_data: ActionCB):
    action = callback_data.action
    order_id = callback_data.order_id
    
    if action == "check":
        await callback.answer("🔄 جاري التحقق من الكود...")
        code = await fivesim.check_sms(order_id)
        if code:
            await callback.message.edit_text(
                f"🎉 <b>تم وصول الكود بنجاح!</b>\n\n✉️ كود التفعيل: <code>{code}</code>\n\nشكراً لاستخدامك خدماتنا. ❤️",
                parse_mode="HTML"
            )
        else:
            await callback.answer("⏳ الكود لم يصل بعد، انتظر قليلاً وجرب التحديث مرة أخرى.", show_alert=True)
            
    elif action == "cancel":
        await fivesim.cancel_order(order_id)
        await callback.message.edit_text("🚫 تم إرسال طلب الإلغاء للمزود.")

