"""
Keyboard builders - all inline keyboards
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import PLAN_LABELS
from database.db import get_all_prices, get_setting


def main_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💎 Obuna Rejalar", callback_data="show_plans"),
        InlineKeyboardButton(text="📢 Reklama Berish", callback_data="submit_ad"),
    )
    builder.row(
        InlineKeyboardButton(text="📋 Mening Reklamalarim", callback_data="my_ads"),
        InlineKeyboardButton(text="ℹ️ Yordam", callback_data="help"),
    )
    return builder.as_markup()


def subscription_plans_keyboard():
    builder = InlineKeyboardBuilder()
    prices = get_all_prices()
    plans_order = ["1_day", "3_days", "7_days", "1_month", "3_months", "1_year"]
    for plan in plans_order:
        price = prices.get(plan, 0)
        label = PLAN_LABELS.get(plan, plan)
        builder.row(
            InlineKeyboardButton(
                text=f"{label} — {price:,} so'm",
                callback_data=f"plan_{plan}"
            )
        )
    builder.row(InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_main"))
    return builder.as_markup()


def payment_confirm_keyboard(plan):
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="✅ Chek Yubordim", callback_data=f"receipt_sent_{plan}"))
    builder.row(InlineKeyboardButton(text="🔙 Orqaga", callback_data="show_plans"))
    return builder.as_markup()


def schedule_keyboard():
    builder = InlineKeyboardBuilder()
    schedules = [
        ("🕐 Kuniga 1 marta", "schedule_1"),
        ("🕑 Kuniga 2 marta", "schedule_2"),
        ("🕒 Kuniga 3 marta", "schedule_3"),
        ("🕓 Kuniga 4 marta", "schedule_4"),
        ("🕔 Kuniga 5 marta", "schedule_5"),
    ]
    for label, data in schedules:
        builder.row(InlineKeyboardButton(text=label, callback_data=data))
    builder.row(InlineKeyboardButton(text="❌ Bekor Qilish", callback_data="cancel"))
    return builder.as_markup()


def admin_payment_keyboard(payment_id, user_id):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_{payment_id}_{user_id}"),
        InlineKeyboardButton(text="❌ Rad Etish", callback_data=f"reject_{payment_id}_{user_id}"),
    )
    return builder.as_markup()


def admin_panel_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💳 Kutayotgan To'lovlar", callback_data="admin_pending"),
        InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users"),
    )
    builder.row(
        InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats"),
        InlineKeyboardButton(text="📣 Xabar Yuborish", callback_data="admin_broadcast"),
    )
    builder.row(
        InlineKeyboardButton(text="💰 Narxlarni Tahrirlash", callback_data="admin_prices"),
        InlineKeyboardButton(text="💳 Karta Ma'lumotlari", callback_data="admin_card"),
    )
    builder.row(InlineKeyboardButton(text="📢 Reklamalarni Ko'rish", callback_data="admin_ads"))
    return builder.as_markup()


def admin_prices_keyboard():
    builder = InlineKeyboardBuilder()
    plans_order = ["1_day", "3_days", "7_days", "1_month", "3_months", "1_year"]
    prices = get_all_prices()
    for plan in plans_order:
        label = PLAN_LABELS.get(plan, plan)
        price = prices.get(plan, 0)
        builder.row(
            InlineKeyboardButton(
                text=f"✏️ {label} — {price:,} so'm",
                callback_data=f"edit_price_{plan}"
            )
        )
    builder.row(InlineKeyboardButton(text="🔙 Admin Panel", callback_data="admin_panel"))
    return builder.as_markup()


def cancel_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="❌ Bekor Qilish", callback_data="cancel"))
    return builder.as_markup()


def back_to_main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🏠 Bosh Menu", callback_data="back_main"))
    return builder.as_markup()


def my_ads_keyboard(ads):
    builder = InlineKeyboardBuilder()
    for ad in ads:
        status = "✅" if ad["is_active"] else "⏹"
        builder.row(
            InlineKeyboardButton(
                text=f"{status} #{ad['id']} — {ad['channel_link'][:25]}",
                callback_data=f"ad_detail_{ad['id']}"
            )
        )
    builder.row(InlineKeyboardButton(text="🏠 Bosh Menu", callback_data="back_main"))
    return builder.as_markup()


def ad_detail_keyboard(ad_id, is_active):
    builder = InlineKeyboardBuilder()
    if is_active:
        builder.row(InlineKeyboardButton(text="⏹ To'xtatish", callback_data=f"stop_ad_{ad_id}"))
    builder.row(InlineKeyboardButton(text="🔙 Orqaga", callback_data="my_ads"))
    return builder.as_markup()