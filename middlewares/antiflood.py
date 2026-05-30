from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message
import time

class AntiFloodMiddleware(BaseMiddleware):
    def __init__(self, time_limit: int = 1):
        self.time_limit = time_limit
        self.user_last_msg = {}

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        now = time.time()
        if user_id in self.user_last_msg and now - self.user_last_msg[user_id] < self.time_limit:
            await event.answer("⏳ Iltimos, kamida 1 soniya kuting!")
            return
        self.user_last_msg[user_id] = now
        return await handler(event, data)