import asyncio
import logging
from collections import defaultdict

from .interfaces import INotifier, IRSSParser, IStorage

logger = logging.getLogger(__name__)


class FeedUseCase:
    def __init__(self, storage: IStorage, notifier: INotifier):
        self.storage = storage
        self.notifier = notifier

    async def add_new_feed(self, url: str, chat_id: str):
        if not url.startswith("http"):
            await self.notifier.send_system_message("Неверный URL.", chat_id)
            return

        is_added = await asyncio.to_thread(self.storage.add_feed, url, chat_id)
        if is_added:
            await self.notifier.send_system_message(f"Успешно добавлена RSS: {url}", chat_id)
        else:
            await self.notifier.send_system_message("Эта лента уже есть в вашем списке.", chat_id)

    async def remove_feed(self, url: str, chat_id: str):
        is_removed = await asyncio.to_thread(self.storage.remove_feed, url, chat_id)
        
        if is_removed:
            await self.notifier.send_system_message(f"Лента удалена: {url}", chat_id)
        else:
            await self.notifier.send_system_message(f"Лента не найдена в вашем списке: {url}", chat_id)

    async def list_feeds(self, chat_id: str):
        feeds = await asyncio.to_thread(self.storage.get_feeds_by_chat, chat_id)
        if not feeds:
            await self.notifier.send_system_message("Ваш список лент пуст.", chat_id)
            return
        
        text = "<b>Ваши подписки:</b>\n\n" + "\n".join([f"• {f.url}" for f in feeds])
        await self.notifier.send_system_message(text, chat_id)


class ProcessRSSUseCase:
    def __init__(self, parser: IRSSParser, storage: IStorage, notifier: INotifier):
        self.parser = parser
        self.storage = storage
        self.notifier = notifier

    async def execute(self):
        logger.info("Запуск проверки RSS лент...")
        feeds = await asyncio.to_thread(self.storage.get_all_feeds)
        
        url_subscribers = defaultdict(list)
        for feed in feeds:
            url_subscribers[feed.url].append(feed.chat_id)

        tasks = [self._process_single_url(url, chat_ids) for url, chat_ids in url_subscribers.items()]
        await asyncio.gather(*tasks)

    async def _process_single_url(self, url, chat_ids):
        try:
            posts = await asyncio.to_thread(self.parser.fetch_latest_posts, url)
            for post in reversed(posts):
                is_exists = await asyncio.to_thread(self.storage.is_post_exists, post.content_hash)
                if not is_exists:
                    for chat_id in chat_ids:
                        await self.notifier.send_notification(post, chat_id)
                    await asyncio.to_thread(self.storage.save_post, post)
        except Exception as e:
            logger.error(f"Ошибка при обработке ленты {url}: {e}")
