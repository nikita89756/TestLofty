import logging

from aiogram import Bot

from core.interfaces import INotifier
from core.schemas import Post

logger = logging.getLogger(__name__)


class Notifier(INotifier):
    def __init__(self, bot: Bot):
        self.bot = bot

    async def send_notification(self, post: Post, chat_id: str) -> bool:
        text = f"<b>{post.title}</b>\n\n<a href='{post.link}'>Читать далее</a>"
        try:
            await self.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
            return True
        except Exception as e:
            logger.error(f"Ошибка отправки поста пользователю {chat_id}: {e}")
            return False

    async def send_system_message(self, text: str, chat_id: str) -> None:
        try:
            await self.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения пользователю {chat_id}: {e}")
