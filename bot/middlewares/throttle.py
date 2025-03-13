"""
Simple per-user throttle middleware.
Drops messages if a user sends too fast.
"""

import time
from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject
from cachetools import TTLCache
from bot.config import settings


class ThrottleMiddleware(BaseMiddleware):
    def __init__(self):
        self._cache: TTLCache = TTLCache(
            maxsize=10_000,
            ttl=settings.rate_limit_seconds,
        )

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id if event.from_user else None
        if user_id and user_id in self._cache:
            await event.answer(
                "⏳ Easy, agent. One request at a time.",
                show_alert=False,
            )
            return

        if user_id:
            self._cache[user_id] = True

        return await handler(event, data)
