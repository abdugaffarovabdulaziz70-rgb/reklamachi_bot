import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "8982557309:AAFHWUT1u4Wo3NZkVkO69lXUyjhb5Co9LTQ")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8750450749"))
CARD_NUMBER = os.getenv("CARD_NUMBER", "5614682011137108")
CARD_HOLDER = os.getenv("CARD_HOLDER", "DOLIYEVA H")

DEFAULT_PRICES = {
    "1_day": 10000,
    "3_days": 25000,
    "7_days": 50000,
    "1_month": 150000,
    "3_months": 400000,
    "1_year": 1500000,
}

PLAN_LABELS = {
    "1_day": "1️⃣ 1 Kun",
    "3_days": "3️⃣ 3 Kun",
    "7_days": "7️⃣ 7 Kun",
    "1_month": "📅 1 Oy",
    "3_months": "🗓 3 Oy",
    "1_year": "🎯 1 Yil",
}

PLAN_DAYS = {
    "1_day": 1,
    "3_days": 3,
    "7_days": 7,
    "1_month": 30,
    "3_months": 90,
    "1_year": 365,
}

DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "bot_database.db"))
