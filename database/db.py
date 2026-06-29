"""
Database module - handles all SQLite operations
"""

import sqlite3
from datetime import datetime, timedelta

from config import DB_PATH, DEFAULT_PRICES


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            user_id INTEGER UNIQUE NOT NULL,
            username TEXT,
            full_name TEXT,
            joined_at TEXT DEFAULT (datetime('now')),
            is_subscribed INTEGER DEFAULT 0,
            subscription_plan TEXT,
            subscription_expires TEXT,
            is_blocked INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plan TEXT NOT NULL,
            amount INTEGER NOT NULL,
            receipt_file_id TEXT,
            status TEXT DEFAULT 'pending',
            submitted_at TEXT DEFAULT (datetime('now')),
            reviewed_at TEXT,
            reviewed_by INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS advertisements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content_type TEXT NOT NULL,
            file_id TEXT,
            caption TEXT,
            text TEXT,
            channel_link TEXT NOT NULL,
            schedule INTEGER NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            last_posted TEXT,
            next_post TEXT,
            post_count INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    for plan, price in DEFAULT_PRICES.items():
        cursor.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            (f"price_{plan}", str(price))
        )

    conn.commit()
    conn.close()


def upsert_user(user_id, username, full_name):
    conn = get_connection()
    conn.execute("""
        INSERT INTO users (user_id, username, full_name)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            full_name = excluded.full_name
    """, (user_id, username, full_name))
    conn.commit()
    conn.close()


def get_user(user_id):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return user


def get_all_users():
    conn = get_connection()
    users = conn.execute("SELECT * FROM users WHERE is_blocked = 0").fetchall()
    conn.close()
    return users


def set_user_subscription(user_id, plan, days):
    expires = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    conn.execute("""
        UPDATE users SET is_subscribed = 1, subscription_plan = ?, subscription_expires = ?
        WHERE user_id = ?
    """, (plan, expires, user_id))
    conn.commit()
    conn.close()


def check_subscription(user_id):
    user = get_user(user_id)
    if not user or not user["is_subscribed"]:
        return False
    if user["subscription_expires"]:
        expires = datetime.strptime(user["subscription_expires"], "%Y-%m-%d %H:%M:%S")
        if datetime.now() > expires:
            conn = get_connection()
            conn.execute("UPDATE users SET is_subscribed = 0 WHERE user_id = ?", (user_id,))
            conn.commit()
            conn.close()
            return False
    return True


def create_payment(user_id, plan, amount, receipt_file_id):
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO payments (user_id, plan, amount, receipt_file_id) VALUES (?, ?, ?, ?)",
        (user_id, plan, amount, receipt_file_id)
    )
    payment_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return payment_id


def get_pending_payments():
    conn = get_connection()
    payments = conn.execute(
        "SELECT * FROM payments WHERE status = 'pending' ORDER BY submitted_at DESC"
    ).fetchall()
    conn.close()
    return payments


def update_payment_status(payment_id, status, admin_id):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    conn.execute(
        "UPDATE payments SET status = ?, reviewed_at = ?, reviewed_by = ? WHERE id = ?",
        (status, now, admin_id, payment_id)
    )
    conn.commit()
    conn.close()


def get_payment(payment_id):
    conn = get_connection()
    payment = conn.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()
    conn.close()
    return payment


def create_advertisement(user_id, content_type, file_id, caption, text, channel_link, schedule):
    now = datetime.now()
    interval_minutes = (24 * 60) // schedule
    next_post = (now + timedelta(minutes=interval_minutes)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    cursor = conn.execute("""
        INSERT INTO advertisements
            (user_id, content_type, file_id, caption, text, channel_link, schedule, next_post)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, content_type, file_id, caption, text, channel_link, schedule, next_post))
    ad_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return ad_id


def get_due_advertisements():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    ads = conn.execute(
        "SELECT * FROM advertisements WHERE is_active = 1 AND next_post <= ?", (now,)
    ).fetchall()
    conn.close()
    return ads


def update_ad_after_post(ad_id, schedule):
    now = datetime.now()
    interval_minutes = (24 * 60) // schedule
    next_post = (now + timedelta(minutes=interval_minutes)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    conn.execute("""
        UPDATE advertisements
        SET last_posted = ?, next_post = ?, post_count = post_count + 1
        WHERE id = ?
    """, (now.strftime("%Y-%m-%d %H:%M:%S"), next_post, ad_id))
    conn.commit()
    conn.close()


def get_user_advertisements(user_id):
    conn = get_connection()
    ads = conn.execute(
        "SELECT * FROM advertisements WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    conn.close()
    return ads


def deactivate_advertisement(ad_id):
    conn = get_connection()
    conn.execute("UPDATE advertisements SET is_active = 0 WHERE id = ?", (ad_id,))
    conn.commit()
    conn.close()


def get_setting(key):
    conn = get_connection()
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    conn.close()
    return row["value"] if row else None


def set_setting(key, value):
    conn = get_connection()
    conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value)
    )
    conn.commit()
    conn.close()


def get_all_prices():
    conn = get_connection()
    rows = conn.execute("SELECT key, value FROM settings WHERE key LIKE 'price_%'").fetchall()
    conn.close()
    return {row["key"].replace("price_", ""): int(row["value"]) for row in rows}


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_stats():
    conn = get_connection()
    total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    active_subs = conn.execute("SELECT COUNT(*) FROM users WHERE is_subscribed = 1").fetchone()[0]
    pending_payments = conn.execute("SELECT COUNT(*) FROM payments WHERE status = 'pending'").fetchone()[0]
    total_ads = conn.execute("SELECT COUNT(*) FROM advertisements WHERE is_active = 1").fetchone()[0]
    total_payments = conn.execute("SELECT COUNT(*) FROM payments WHERE status = 'approved'").fetchone()[0]
    conn.close()
    return {
        "total_users": total_users,
        "active_subs": active_subs,
        "pending_payments": pending_payments,
        "active_ads": total_ads,
        "approved_payments": total_payments,
    }