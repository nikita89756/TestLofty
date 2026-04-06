import hashlib
from datetime import datetime
from time import mktime

import feedparser
import requests

from core.interfaces import IRSSParser
from core.schemas import Post


class RSSParser(IRSSParser):
    def fetch_latest_posts(self, url: str) -> list[Post]:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        feed = feedparser.parse(response.text)
        posts = []
        
        for entry in feed.entries:
            link = getattr(entry, 'link', '')
            title = getattr(entry, 'title', 'Без заголовка')
            content_hash = hashlib.sha256(link.encode('utf-8')).hexdigest()
            
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                dt = datetime.fromtimestamp(mktime(entry.published_parsed))
            else:
                dt = datetime.now()

            posts.append(Post(title=title, link=link, published_at=dt, content_hash=content_hash))
            
        return posts
