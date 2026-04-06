from abc import ABC, abstractmethod
from typing import List

from .schemas import Feed, Post


class IStorage(ABC):
    @abstractmethod
    def add_feed(self, url: str, chat_id: str) -> bool: pass

    @abstractmethod
    def remove_feed(self, url: str, chat_id: str) -> bool: pass

    @abstractmethod
    def get_feeds_by_chat(self, chat_id: str) -> List[Feed]: pass
   
    @abstractmethod
    def get_all_feeds(self) -> List[Feed]: pass

    @abstractmethod
    def is_post_exists(self, content_hash: str) -> bool: pass

    @abstractmethod
    def save_post(self, post: Post) -> None: pass


class IRSSParser(ABC):
    @abstractmethod
    def fetch_latest_posts(self, url: str) -> List[Post]: pass


class INotifier(ABC):
    @abstractmethod
    async def send_notification(self, post: Post, chat_id: str) -> bool: pass
  
    @abstractmethod
    async def send_system_message(self, text: str, chat_id: str) -> None: pass
