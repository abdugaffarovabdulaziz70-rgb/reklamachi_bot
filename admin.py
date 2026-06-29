"""
Full admin panel - payments, users, stats, broadcast, prices, card, ads
"""

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

from database.db import (
    get_pending_payments, get_payment, update_payment_status,
    set_user_subscription, get_all_users, get_stats,
    get_user, set_setting, get_setting, get_all_prices,
    get_connection, deactivate_advertisement
)
from keyboards.keyboards import (
    admin_panel_keyboard, admin_prices_keyboard, cancel_keyboard
)
from utils.states import AdminStates
from utils.helpers import get_plan_days, format_schedule_label
from config import ADMIN_ID, PLAN_LABELS

router = Router()


def is_admin(user_id):
    return user_id == ADMIN_ID


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q!")
        return
    await message.answer(
        "🔐 <b>ADMIN PANEL</b>\n"
        "━━━━━━━━━━━━━━━━\n\n"
        "👋 Xush kelibsiz, Administrator!\n\n"
        "🛠️ Kerakli bo'limni tanlang:",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_panel")
async def admin_panel_callback(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    await state.clear()
    await callback.message.edit_text(
        "🔐 <b>ADMIN PANEL</b>\n\nKerakli bo'limni tanlang:",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_pending")
async def view_pending_payments(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    payments = get_pending_payments()
    count = len(payments)
    if count == 0:
        msg = "✅ <b>Kutayotgan to'lovlar yo'q!</b>"
    else:
        msg = f"💳 <b>{count} ta kutayotgan to'lov bor.</b>\n\nYuqoridagi xabarlardagi tugmalardan foydalaning."
    await callback.message.edit_text(msg, reply_markup=admin_panel_keyboard(), parse_mode="HTML")


@router.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    parts = callback.data.split("_")
    payment_id, user_id = int(parts[1]), int(parts[2])
    payment = get_payment(payment_id)
    if not payment or payment["status"] != "pending":
        await callback.answer("⚠️ Bu to'lov allaqachon ko'rib chiqilgan!")
        return
    plan = payment["plan"]
    days = get_plan_days(plan)
    update_payment_status(payment_id, "approved", callback.from_user.id)
    set_user_subscription(user_id, plan, days)
    label = PLAN_LABELS.get(plan, plan)
    try:
        await bot.send_message(
            user_id,
            f"🎉 <b>OBUNA TASDIQLANDI!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"✅ To'lovingiz tasdiqlandi!\n\n"
            f"📦 Obuna: <b>{label}</b>\n"
            f"⏰ Muddat: <b>{days} kun</b>\n\n"
            f"🚀 Endi reklama berishingiz mumkin!\n"
            f"📢 \"Reklama Berish\" tugmasini bosing.",
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"Could not notify user {user_id}: {e}")
    await callback.message.edit_caption(
        caption=f"✅ <b>TASDIQLANDI</b> — To'lov #{payment_id}", parse_mode="HTML"
    )
    await callback.answer("✅ Obuna faollashtirildi!")


@router.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    parts = callback.data.split("_")
    payment_id, user_id = int(parts[1]), int(parts[2])
    payment = get_payment(payment_id)
    if not payment or payment["status"] != "pending":
        await callback.answer("⚠️ Bu to'lov allaqachon ko'rib chiqilgan!")
        return
    update_payment_status(payment_id, "rejected", callback.from_user.id)
    try:
        await bot.send_message(
            user_id,
            "❌ <b>TO'LOV RAD ETILDI</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "😔 Afsuski, to'lovingiz tasdiqlanmadi.\n\n"
            "💡 Sabab: Chek noto'g'ri yoki to'lov miqdori mos kelmadi.\n\n"
            "🔄 Qayta to'lov qilib, chek yuboring.",
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"Could not notify user {user_id}: {e}")
    await callback.message.edit_caption(
        caption=f"❌ <b>RAD ETILDI</b> — To'lov #{payment_id}", parse_mode="HTML"
    )
    await callback.answer("❌ To'lov rad etildi!")


@router.callback_query(F.data == "admin_stats")
async def view_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    s = get_stats()
    await callback.message.edit_text(
        f"📊 <b>BOT STATISTIKASI</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"👥 Jami foydalanuvchilar: <b>{s['total_users']}</b>\n"
        f"💎 Faol obunalar: <b>{s['active_subs']}</b>\n"
        f"💳 Kutayotgan to'lovlar: <b>{s['pending_payments']}</b>\n"
        f"✅ Tasdiqlangan to'lovlar: <b>{s['approved_payments']}</b>\n"
        f"📢 Faol reklamalar: <b>{s['active_ads']}</b>",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_users")
async def view_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    users = get_all_users()
    lines = [f"👥 <b>FOYDALANUVCHILAR ({len(users)} ta)</b>\n━━━━━━━━━━━━━━━━━━\n"]
    for u in users[:20]:
        icon = "💎" if u["is_subscribed"] else "👤"
        lines.append(f"{icon} {u['full_name'] or 'Nomsiz'} | <code>{u['user_id']}</code>")
    if len(users) > 20:
        lines.append(f"\n... va yana {len(users) - 20} ta")
    await callback.message.edit_text(
        "\n".join(lines), reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_broadcast")
async def start_broadcast(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.message.edit_text(
        "📣 <b>XABAR YUBORISH</b>\n"
        "━━━━━━━━━━━━━━━━━\n\n"
        "✍️ Barcha foydalanuvchilarga yuboriladigan xabarni yozing:",
        reply_markup=cancel_keyboard(), parse_mode="HTML"
    )


@router.message(AdminStates.waiting_broadcast)
async def send_broadcast(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    users = get_all_users()
    sent = failed = 0
    progress = await message.answer(f"⏳ Yuborilmoqda... 0/{len(users)}")
    for i, user in enumerate(users):
        try:
            if message.photo:
                await bot.send_photo(user["user_id"], message.photo[-1].file_id, caption=message.caption or "")
            elif message.video:
                await bot.send_video(user["user_id"], message.video.file_id, caption=message.caption or "")
            else:
                await bot.send_message(user["user_id"], message.text)
            sent += 1
        except Exception:
            failed += 1
        if (i + 1) % 10 == 0:
            try:
                await progress.edit_text(f"⏳ Yuborilmoqda... {i+1}/{len(users)}")
            except Exception:
                pass
    await state.clear()
    await progress.edit_text(
        f"✅ <b>XABAR YUBORILDI!</b>\n\n✅ Muvaffaqiyatli: {sent}\n❌ Xato: {failed}",
        parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_prices")
async def manage_prices(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    await callback.message.edit_text(
        "💰 <b>NARXLARNI TAHRIRLASH</b>\n\nO'zgartirish uchun rejani tanlang:",
        reply_markup=admin_prices_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("edit_price_"))
async def start_edit_price(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    plan = callback.data.replace("edit_price_", "")
    await state.update_data(editing_plan=plan)
    await state.set_state(AdminStates.waiting_new_price)
    label = PLAN_LABELS.get(plan, plan)
    current = get_setting(f"price_{plan}") or "0"
    await callback.message.edit_text(
        f"✏️ <b>{label}</b> narxini o'zgartiring\n\n"
        f"💰 Joriy narx: <b>{int(current):,} so'm</b>\n\n"
        "Yangi narxni kiriting (faqat raqam):",
        reply_markup=cancel_keyboard(), parse_mode="HTML"
    )


@router.message(AdminStates.waiting_new_price)
async def save_new_price(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    if not message.text.isdigit():
        await message.answer("⚠️ Faqat raqam kiriting! Masalan: <code>50000</code>", parse_mode="HTML")
        return
    data = await state.get_data()
    plan = data.get("editing_plan")
    set_setting(f"price_{plan}", message.text)
    await state.clear()
    label = PLAN_LABELS.get(plan, plan)
    await message.answer(
        f"✅ <b>Narx yangilandi!</b>\n\n📦 {label}\n💰 Yangi narx: <b>{int(message.text):,} so'm</b>",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_card")
async def manage_card(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    from config import CARD_NUMBER, CARD_HOLDER
    card_number = get_setting("card_number") or CARD_NUMBER
    card_holder = get_setting("card_holder") or CARD_HOLDER
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✏️ Karta raqamini o'zgartir", callback_data="edit_card_number"))
    builder.row(InlineKeyboardButton(text="✏️ Karta egasini o'zgartir", callback_data="edit_card_holder"))
    builder.row(InlineKeyboardButton(text="🔙 Admin Panel", callback_data="admin_panel"))
    await callback.message.edit_text(
        f"💳 <b>KARTA MA'LUMOTLARI</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔢 Karta raqami: <code>{card_number}</code>\n"
        f"👤 Karta egasi: <b>{card_holder}</b>",
        reply_markup=builder.as_markup(), parse_mode="HTML"
    )


@router.callback_query(F.data == "edit_card_number")
async def edit_card_number(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.waiting_card_number)
    await callback.message.edit_text("✏️ Yangi karta raqamini kiriting:", reply_markup=cancel_keyboard())


@router.message(AdminStates.waiting_card_number)
async def save_card_number(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    set_setting("card_number", message.text.strip())
    await state.clear()
    await message.answer(
        f"✅ Karta raqami yangilandi!\n<code>{message.text.strip()}</code>",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "edit_card_holder")
async def edit_card_holder(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.waiting_card_holder)
    await callback.message.edit_text("✏️ Yangi karta egasi ismini kiriting:", reply_markup=cancel_keyboard())


@router.message(AdminStates.waiting_card_holder)
async def save_card_holder(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    set_setting("card_holder", message.text.strip().upper())
    await state.clear()
    await message.answer(
        f"✅ Karta egasi yangilandi!\n<b>{message.text.strip().upper()}</b>",
        reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "admin_ads")
async def view_all_ads(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!")
        return
    conn = get_connection()
    ads = conn.execute(
        "SELECT a.*, u.full_name FROM advertisements a "
        "LEFT JOIN users u ON a.user_id = u.user_id "
        "WHERE a.is_active = 1 ORDER BY a.created_at DESC"
    ).fetchall()
    conn.close()
    if not ads:
        await callback.message.edit_text(
            "📢 Faol reklamalar yo'q.", reply_markup=admin_panel_keyboard(), parse_mode="HTML"
        )
        return
    lines = [f"📢 <b>FAOL REKLAMALAR ({len(ads)} ta)</b>\n━━━━━━━━━━━━━━━━━━\n"]
    for ad in ads[:15]:
        lines.append(
            f"🔢 #{ad['id']} | {ad['full_name'] or ad['user_id']}\n"
            f"   📡 {ad['channel_link']} | {format_schedule_label(ad['schedule'])}\n"
            f"   📤 {ad['post_count']} marta joylashtirilgan\n"
        )
    await callback.message.edit_text(
        "\n".join(lines), reply_markup=admin_panel_keyboard(), parse_mode="HTML"
    )