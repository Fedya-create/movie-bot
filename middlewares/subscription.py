from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from aiogram.enums import ChatMemberStatus
from config import REQUIRED_CHANNEL, BOT_TOKEN
from aiogram import Bot
import logging

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        user_id = event.from_user.id
        bot: Bot = data.get("bot")
        if REQUIRED_CHANNEL:
            try:
                member = await bot.get_chat_member(chat_id=REQUIRED_CHANNEL, user_id=user_id)
                if member.status not in [ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR]:
                    # majburiy obuna yo‘q
                    await event.answer(
                        f"⚠️ Botdan foydalanish uchun {REQUIRED_CHANNEL} kanaliga obuna bo‘ling!",
                        show_alert=True if isinstance(event, CallbackQuery) else False
                    )
                    return
            except Exception as e:
                logging.error(f"Subscription check error: {e}")
        return await handler(event, data)