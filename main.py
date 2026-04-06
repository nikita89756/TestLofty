import asyncio
import logging

from aiogram import Bot, Dispatcher, types
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import Command
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import settings
from core.use_cases import FeedUseCase, ProcessRSSUseCase
from infrastructure.notifier import Notifier
from infrastructure.parser import RSSParser
from infrastructure.storage import Storage

logging.basicConfig(level=logging.INFO)


async def main():
    session = AiohttpSession(proxy=settings.proxy_url)
    bot = Bot(token=settings.telegram_bot_token, session=session)
    dp = Dispatcher()

    storage = Storage(db_url=settings.db_url)
    parser = RSSParser()
    bot_adapter = Notifier(bot=bot)

    process_rss_uc = ProcessRSSUseCase(
        parser=parser, storage=storage, notifier=bot_adapter
    )
    feed_uc = FeedUseCase(storage=storage, notifier=bot_adapter)

    @dp.message(Command("start"))
    async def cmd_start(message: types.Message):
        await message.answer(
            "/add <URL> - добавить ленту\n"
            "/list - список твоих лент\n"
            "/remove <URL> — отписаться от ленты"
        )

    @dp.message(Command("add"))
    async def cmd_add(message: types.Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            return await message.answer("Использование: /add https://example.com/rss")

        url = parts[1].strip()
        chat_id = str(message.chat.id)

        await feed_uc.add_new_feed(url, chat_id)

    @dp.message(Command("remove"))
    async def cmd_remove(message: types.Message):
        parts = message.text.split(maxsplit=1)
        if len(parts) < 2:
            return await message.answer(
                "Использование: /remove https://example.com/rss"
            )

        url = parts[1].strip()
        chat_id = str(message.chat.id)
        await feed_uc.remove_feed(url, chat_id)

    @dp.message(Command("list"))
    async def cmd_list(message: types.Message):
        chat_id = str(message.chat.id)
        await feed_uc.list_feeds(chat_id)

    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        process_rss_uc.execute,
        "interval",
        minutes=settings.check_interval_minutes,
        id="rss_check_job",
    )
    scheduler.start()

    logging.info("Бот запущен.")
    await process_rss_uc.execute()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
