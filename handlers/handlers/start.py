"""
/start handler, main menu, subscription plan selection, payment info
"""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database.db import get_user, check_subscription, get_all_prices, get_setting
from keyboards.keyboards import (
    main_menu_keyboard, subscription_plans_keyboard,
    payment_confirm_keyboard, cancel_keyboard
)
from utils.states import PaymentStates
from config import CARD_NUMBER, CARD_HOLDER, PLAN_LABELS

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    text = (
        "╔══════════════════════╗\n"
        "║  🌟 REKLAMACHI BOT 🌟  ║\n"
        "╚══════════════════════╝\n\n"
        f"👋 Xush kelibsiz, <b>{user.first_name}</b>!\n\n"
        "🎯 Bu bot orqali siz:\n"
        "   ✅ Telegram kanallariga reklama berishingiz\n"
        "   ✅ Avtomatik jadval o'rnatishingiz\n"
        "   ✅ Reklamalaringizni boshqarishingiz mumkin!\n\n"
        "📌 Boshlash uchun quyidagi menyudan foydalaning:"
    )
    await message.answer(text, reply_markup=main_menu_keyboard(), parse_mode="HTML")


@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "🏠 <b>Bosh Menu</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "show_plans")
async def show_plans(callback: CallbackQuery):
    db_user = get_user(callback.from_user.id)
    is_sub = check_subscription(callback.from_user.id)
    sub_status = ""
    if is_sub and db_user:
        sub_status = (
            f"\n✅ <b>Sizning obunangiz faol!</b>\n"
            f"📅 Tugash sanasi: {db_user['subscription_expires'][:10]}\n\n"
        )
    text = (
        "💎 <b>OBUNA REJALARI</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"{sub_status}"
        "🎁 Obuna sotib oling va reklamalaringizni\n"
        "   avtomatik ravishda joylashtiring!\n\n"
        "💡 Kerakli rejani tanlang:"
    )
    await callback.message.edit_text(
        text, reply_markup=subscription_plans_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("plan_"))
async def select_plan(callback: CallbackQuery, state: FSMContext):
    plan = callback.data.replace("plan_", "")
    prices = get_all_prices()
    price = prices.get(plan, 0)
    label = PLAN_LABELS.get(plan, plan)
    await state.update_data(selected_plan=plan, plan_price=price)

    card_number = get_setting("card_number") or CARD_NUMBER
    card_holder = get_setting("card_holder") or CARD_HOLDER

    text = (
        f"💳 <b>TO'LOV MA'LUMOTLARI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📦 Tanlangan Reja: <b>{label}</b>\n"
        f"💰 To'lov Miqdori: <b>{price:,} so'm</b>\n\n"
        f"🏦 <b>Karta Ma'lumotlari:</b>\n"
        f"┌─────────────────────\n"
        f"│ 💳 Karta Raqami:\n"
        f"│ <code>{card_number}</code>\n"
        f"│ 👤 Karta Egasi:\n"
        f"│ <b>{card_holder}</b>\n"
        f"└─────────────────────\n\n"
        f"💳 To'lovni amalga oshirgach, chek (skrinshot)ni yuboring.\n"
        f"✅ Administratorlarimiz to'lovingizni tekshiradi.\n"
        f"⏳ Tasdiqlangandan so'ng sizga albatta javob qaytariladi.\n\n"
        f"👇 To'lovdan keyin tugmani bosing:"
    )
    await callback.message.edit_text(
        text, reply_markup=payment_confirm_keyboard(plan), parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("receipt_sent_"))
async def ask_for_receipt(callback: CallbackQuery, state: FSMContext):
    plan = callback.data.replace("receipt_sent_", "")
    await state.update_data(selected_plan=plan)
    await state.set_state(PaymentStates.waiting_receipt)
    await callback.message.edit_text(
        "📸 <b>CHEK YUBORISH</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "📤 Iltimos, to'lov cheki (skrinshot)ni shu yerga yuboring.\n\n"
        "⚠️ <i>Faqat rasm (screenshot) formatida yuboring</i>",
        reply_markup=cancel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "help")
async def show_help(callback: CallbackQuery):
    text = (
        "ℹ️ <b>YORDAM</b>\n"
        "━━━━━━━━━━━━━━━━\n\n"
        "🤖 <b>Bot qanday ishlaydi?</b>\n\n"
        "1️⃣ Obuna rejasini tanlang\n"
        "2️⃣ To'lovni amalga oshiring\n"
        "3️⃣ Chekni yuboring\n"
        "4️⃣ Administrator tasdiqlaydi\n"
        "5️⃣ Reklamangizni yuboring\n"
        "6️⃣ Kanal va jadvalni tanlang\n"
        "7️⃣ Reklama avtomatik joylashadi! 🎉\n\n"
        "📞 <b>Muammo bo'lsa:</b> Admin bilan bog'laning"
    )
    await callback.message.edit_text(
        text, reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )