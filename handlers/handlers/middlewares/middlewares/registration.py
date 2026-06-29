"""
Auto-register every user on first interaction
"""

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable
from database.db import upsert_user


class UserRegistrationMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = None
        if isinstance(event, Message) and event.from_user:
            user = event.from_user
        elif isinstance(event, CallbackQuery) and event.from_user:
            user = event.from_user
        if user:
            upsert_user(user.id, user.username or "", user.full_name or "")
        return await handler(event, data)
