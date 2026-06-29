"""
Background scheduler - auto-posts ads to channels every minute
"""

import asyncio
import logging
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest
from database.db import get_due_advertisements, update_ad_after_post, deactivate_advertisement

logger = logging.getLogger(__name__)


async def post_single_ad(bot: Bot, ad: dict) -> bool:
    channel_id = ad["channel_link"]
    if channel_id.startswith("https://t.me/"):
        channel_id = "@" + channel_id.replace("https://t.me/", "")
    elif not channel_id.startswith("@") and not channel_id.lstrip("-").isdigit():
        channel_id = "@" + channel_id

    try:
        if ad["content_type"] == "photo":
            await bot.send_photo(channel_id, photo=ad["file_id"], caption=ad["caption"] or None)
        elif ad["content_type"] == "video":
            await bot.send_video(channel_id, video=ad["file_id"], caption=ad["caption"] or None)
        else:
            await bot.send_message(channel_id, text=ad["text"])
        return True

    except TelegramForbiddenError:
        logger.warning(f"Bot kicked from {channel_id}, deactivating ad #{ad['id']}")
        deactivate_advertisement(ad["id"])
        try:
            await bot.send_message(
                ad["user_id"],
                f"⚠️ <b>Reklama #{ad['id']} to'xtatildi!</b>\n\n"
                f"📡 Kanal: <code>{ad['channel_link']}</code>\n\n"
                f"❌ Bot kanaldan chiqarib yuborilgan yoki admin huquqi olib qo'yilgan.",
                parse_mode="HTML"
            )
        except Exception:
            pass
        return False

    except Exception as e:
        logger.error(f"Error posting ad #{ad['id']}: {e}")
        return False


async def scheduler_loop(bot: Bot):
    logger.info("[SCHEDULER] Started — checking every 60 seconds")
    while True:
        try:
            due_ads = get_due_advertisements()
            for ad in due_ads:
                success = await post_single_ad(bot, dict(ad))
                if success:
                    update_ad_after_post(ad["id"], ad["schedule"])
                    logger.info(f"[SCHEDULER] Ad #{ad['id']} posted to {ad['channel_link']}")
                await asyncio.sleep(0.5)
        except Exception as e:
            logger.error(f"[SCHEDULER] Loop error: {e}")
        await asyncio.sleep(60)