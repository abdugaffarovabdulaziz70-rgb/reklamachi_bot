"""
Bot configuration settings
"""

# Bot token from @BotFather
BOT_TOKEN = "8982557309:AAFHWUT1u4Wo3NZkVkO69lXUyjhb5Co9LTQ"

# Admin Telegram ID
ADMIN_ID = 8750450749

# Payment card information
CARD_NUMBER = "5614682011137108"
CARD_HOLDER = "DOLIYEVA H"

# Default subscription prices (in UZS)
DEFAULT_PRICES = {
    "1_day": 10000,
    "3_days": 25000,
    "7_days": 50000,
    "1_month": 150000,
    "3_months": 400000,
    "1_year": 1500000,
}

# Subscription plan labels
PLAN_LABELS = {
    "1_day": "1️⃣ 1 Kun",
    "3_days": "3️⃣ 3 Kun",
    "7_days": "7️⃣ 7 Kun",
    "1_month": "📅 1 Oy",
    "3_months": "🗓 3 Oy",
    "1_year": "🎯 1 Yil",
}

# Subscription duration in days
PLAN_DAYS = {
    "1_day": 1,
    "3_days": 3,
    "7_days": 7,
    "1_month": 30,
    "3_months": 90,
    "1_year": 365,
}

# Database file path
DB_PATH = "bot_database.db"