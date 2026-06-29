"""
Receipt upload and admin notification
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.db import create_payment, get_all_prices
from keyboards.keyboards import admin_payment_keyboard, main_menu_keyboard
from utils.states import PaymentStates
from config import ADMIN_ID, PLAN_LABELS

router = Router()


@router.message(PaymentStates.waiting_receipt, F.photo)
async def receive_receipt_photo(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    plan = data.get("selected_plan")
    prices = get_all_prices()
    price = prices.get(plan, 0)
    label = PLAN_LABELS.get(plan, plan)
    file_id = message.photo[-1].file_id
    user = message.from_user

    payment_id = create_payment(user.id, plan, price, file_id)

    username_text = f"@{user.username}" if user.username else "yo'q"
    admin_text = (
        f"🔔 <b>YANGI TO'LOV SO'ROVI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 Foydalanuvchi: <b>{user.full_name}</b>\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📱 Username: {username_text}\n\n"
        f"📦 Reja: <b>{label}</b>\n"
        f"💰 Miqdor: <b>{price:,} so'm</b>\n"
        f"🔢 To'lov ID: <code>#{payment_id}</code>\n\n"
        f"👇 To'lovni tekshiring:"
    )
    try:
        await bot.send_photo(
            chat_id=ADMIN_ID,
            photo=file_id,
            caption=admin_text,
            reply_markup=admin_payment_keyboard(payment_id, user.id),
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"[ERROR] Could not notify admin: {e}")

    await state.clear()
    await message.answer(
        "✅ <b>CHEK QABUL QILINDI!</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📤 Chekingiz administratorga yuborildi.\n\n"
        "💳 To'lovni amalga oshirgach, chek (skrinshot)ni yuboring.\n"
        "✅ Administratorlarimiz to'lovingizni tekshiradi.\n"
        "⏳ Tasdiqlangandan so'ng sizga albatta javob qaytariladi.",
        reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )


@router.message(PaymentStates.waiting_receipt, ~F.photo)
async def receipt_wrong_format(message: Message):
    await message.answer(
        "⚠️ <b>Noto'g'ri format!</b>\n\n"
        "📸 Iltimos, to'lov chekini <b>rasm</b> (screenshot) sifatida yuboring.",
        parse_mode="HTML"
    )


@router.callback_query(F.data == "cancel")
async def cancel_action(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "❌ <b>Bekor qilindi</b>\n\n🏠 Bosh menyuga qaytdingiz:",
        reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )