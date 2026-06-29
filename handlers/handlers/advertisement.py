"""
Ad submission, channel verification, scheduling, and management
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest

from database.db import (
    check_subscription, create_advertisement,
    get_user_advertisements, deactivate_advertisement, get_connection
)
from keyboards.keyboards import (
    schedule_keyboard, cancel_keyboard, main_menu_keyboard,
    my_ads_keyboard, ad_detail_keyboard
)
from utils.states import AdStates
from utils.helpers import format_schedule_label

router = Router()


@router.callback_query(F.data == "submit_ad")
async def start_ad_submission(callback: CallbackQuery, state: FSMContext):
    if not check_subscription(callback.from_user.id):
        from keyboards.keyboards import subscription_plans_keyboard
        await callback.message.edit_text(
            "🔒 <b>OBUNA KERAK</b>\n"
            "━━━━━━━━━━━━━━━━━\n\n"
            "❌ Reklama berish uchun avval obuna sotib olishingiz kerak!\n\n"
            "💎 Obuna rejalarini ko'rish uchun quyidagi tugmani bosing:",
            reply_markup=subscription_plans_keyboard(), parse_mode="HTML"
        )
        return

    await state.set_state(AdStates.waiting_content)
    await callback.message.edit_text(
        "📢 <b>REKLAMA YUBORISH</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 Reklamangizni yuboring:\n\n"
        "   🖊️ Matn\n"
        "   🖼️ Rasm + izoh\n"
        "   🎬 Video + izoh\n\n"
        "👇 Reklamangizni shu yerga yuboring:",
        reply_markup=cancel_keyboard(), parse_mode="HTML"
    )


@router.message(AdStates.waiting_content, F.text | F.photo | F.video)
async def receive_ad_content(message: Message, state: FSMContext):
    if message.photo:
        content_type, file_id = "photo", message.photo[-1].file_id
        caption, text_content = message.caption or "", ""
    elif message.video:
        content_type, file_id = "video", message.video.file_id
        caption, text_content = message.caption or "", ""
    else:
        content_type, file_id = "text", ""
        caption, text_content = "", message.text

    await state.update_data(
        content_type=content_type, file_id=file_id,
        caption=caption, text_content=text_content
    )
    await state.set_state(AdStates.waiting_channel)
    await message.answer(
        "✅ <b>Reklama qabul qilindi!</b>\n\n"
        "📡 <b>Kanal havolasini yuboring</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📌 Reklama joylashtirilishi kerak bo'lgan\n"
        "   Telegram kanal havolasini yuboring.\n\n"
        "📝 Misol: <code>https://t.me/kanalingiz</code>\n"
        "   yoki <code>@kanalingiz</code>\n\n"
        "⚠️ Bot kanalda <b>administrator</b> bo'lishi kerak!",
        reply_markup=cancel_keyboard(), parse_mode="HTML"
    )


@router.message(AdStates.waiting_channel, F.text)
async def receive_channel_link(message: Message, state: FSMContext, bot: Bot):
    channel_link = message.text.strip()
    if channel_link.startswith("https://t.me/"):
        channel_id = "@" + channel_link.replace("https://t.me/", "")
    elif not channel_link.startswith("@"):
        channel_id = "@" + channel_link
    else:
        channel_id = channel_link

    await message.answer("🔍 Kanal tekshirilmoqda...")

    try:
        bot_member = await bot.get_chat_member(channel_id, (await bot.get_me()).id)
        if bot_member.status not in ("administrator", "creator"):
            raise Exception("Not admin")
    except TelegramForbiddenError:
        await message.answer(
            "❌ <b>Bot kanalga kira olmadi!</b>\n\n"
            "🔧 Iltimos:\n"
            "1️⃣ Botni kanalingizga qo'shing\n"
            "2️⃣ Botga <b>Administrator</b> huquqi bering\n"
            "3️⃣ So'ng kanal havolasini qayta yuboring",
            reply_markup=cancel_keyboard(), parse_mode="HTML"
        )
        return
    except Exception:
        await message.answer(
            "⚠️ <b>Bot kanalda administrator emas!</b>\n\n"
            f"📡 Kanal: <code>{channel_link}</code>\n\n"
            "🔧 Iltimos:\n"
            "1️⃣ Kanalga o'ting: Admin → Adminlar\n"
            "2️⃣ Botni admin sifatida qo'shing\n"
            "3️⃣ \"Post xabarlar\" ruxsatini bering\n"
            "4️⃣ Kanal havolasini qayta yuboring",
            reply_markup=cancel_keyboard(), parse_mode="HTML"
        )
        return

    await state.update_data(channel_link=channel_link, channel_id=channel_id)
    await state.set_state(AdStates.waiting_schedule)
    await message.answer(
        "✅ <b>Kanal tasdiqlandi!</b>\n\n"
        "🕐 <b>JADVAL TANLANG</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "⏰ Reklama qancha marta joylashtirilsin?\n\n"
        "👇 Jadvalni tanlang:",
        reply_markup=schedule_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("schedule_"), AdStates.waiting_schedule)
async def receive_schedule(callback: CallbackQuery, state: FSMContext):
    schedule = int(callback.data.replace("schedule_", ""))
    data = await state.get_data()
    ad_id = create_advertisement(
        user_id=callback.from_user.id,
        content_type=data["content_type"],
        file_id=data.get("file_id", ""),
        caption=data.get("caption", ""),
        text=data.get("text_content", ""),
        channel_link=data["channel_link"],
        schedule=schedule
    )
    await state.clear()
    schedule_label = format_schedule_label(schedule)
    await callback.message.edit_text(
        f"🎉 <b>REKLAMA YARATILDI!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔢 Reklama ID: <b>#{ad_id}</b>\n"
        f"📡 Kanal: <code>{data['channel_link']}</code>\n"
        f"⏰ Jadval: <b>{schedule_label}</b>\n\n"
        f"✅ Reklamangiz avtomatik ravishda joylashtiriladi!\n"
        f"📋 \"Mening Reklamalarim\" bo'limida kuzating.",
        reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )


@router.callback_query(F.data == "my_ads")
async def show_my_ads(callback: CallbackQuery):
    ads = get_user_advertisements(callback.from_user.id)
    if not ads:
        await callback.message.edit_text(
            "📋 <b>MENING REKLAMALARIM</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━\n\n"
            "❌ Sizda hali hech qanday reklama yo'q.\n\n"
            "➕ Yangi reklama berish uchun \"📢 Reklama Berish\" tugmasini bosing.",
            reply_markup=main_menu_keyboard(), parse_mode="HTML"
        )
        return
    active_count = sum(1 for ad in ads if ad["is_active"])
    await callback.message.edit_text(
        f"📋 <b>MENING REKLAMALARIM</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✅ Faol reklamalar: <b>{active_count}</b>\n"
        f"📊 Jami reklamalar: <b>{len(ads)}</b>\n\n"
        f"👇 Batafsil ko'rish uchun tanlang:",
        reply_markup=my_ads_keyboard(ads), parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("ad_detail_"))
async def show_ad_detail(callback: CallbackQuery):
    ad_id = int(callback.data.replace("ad_detail_", ""))
    conn = get_connection()
    ad = conn.execute("SELECT * FROM advertisements WHERE id = ?", (ad_id,)).fetchone()
    conn.close()
    if not ad:
        await callback.answer("Reklama topilmadi!")
        return
    status = "✅ Faol" if ad["is_active"] else "⏹ To'xtatilgan"
    await callback.message.edit_text(
        f"📢 <b>REKLAMA #{ad_id}</b>\n"
        f"━━━━━━━━━━━━━━━━━\n\n"
        f"📡 Kanal: <code>{ad['channel_link']}</code>\n"
        f"📊 Status: {status}\n"
        f"⏰ Jadval: {format_schedule_label(ad['schedule'])}\n"
        f"📤 Joylashtirilgan: <b>{ad['post_count']} marta</b>\n"
        f"📅 Yaratilgan: {ad['created_at'][:10]}\n"
        f"🔜 Keyingi post: {ad['next_post'][:16] if ad['next_post'] else "Noma'lum"}",
        reply_markup=ad_detail_keyboard(ad_id, bool(ad["is_active"])),
        parse_mode="HTML"
    )


@router.callback_query(F.data.startswith("stop_ad_"))
async def stop_advertisement(callback: CallbackQuery):
    ad_id = int(callback.data.replace("stop_ad_", ""))
    deactivate_advertisement(ad_id)
    await callback.answer("✅ Reklama to'xtatildi!")
    await callback.message.edit_text(
        "⏹ <b>Reklama to'xtatildi!</b>",
        reply_markup=main_menu_keyboard(), parse_mode="HTML"
    )