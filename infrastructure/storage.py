from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import declarative_base, sessionmaker

from core.interfaces import IStorage
from core.schemas import Feed, Post

Base = declarative_base()


class PostModel(Base):
    __tablename__ = 'posts'
    id = Column(Integer, primary_key=True, autoincrement=True)
    link = Column(String, nullable=False)
    content_hash = Column(String(64), unique=True, nullable=False, index=True)


class FeedModel(Base):
    __tablename__ = 'feeds'
    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(String, nullable=False)
    chat_id = Column(String, nullable=False) 
    added_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint('url', 'chat_id', name='_url_chat_uc'),)


class Storage(IStorage):
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def add_feed(self, url: str, chat_id: str) -> bool:
        with self.Session() as session:
            exists = session.query(FeedModel).filter_by(url=url, chat_id=chat_id).first()
            if exists:
                return False
            session.add(FeedModel(url=url, chat_id=chat_id))
            session.commit()
            return True
           
    def remove_feed(self, url: str, chat_id: str) -> bool:
        with self.Session() as session:
            feed = session.query(FeedModel).filter_by(url=url, chat_id=chat_id).first()
            if feed:
                session.delete(feed)
                session.commit()
                return True
            return False

    def get_feeds_by_chat(self, chat_id: str) -> list[Feed]:
        with self.Session() as session:
            db_feeds = session.query(FeedModel).filter_by(chat_id=chat_id).all()
            return [Feed(url=f.url, chat_id=f.chat_id, added_at=f.added_at) for f in db_feeds]

    def get_all_feeds(self) -> list[Feed]:
        with self.Session() as session:
            db_feeds = session.query(FeedModel).all()
            return [Feed(url=f.url, chat_id=f.chat_id, added_at=f.added_at) for f in db_feeds]

    def is_post_exists(self, content_hash: str) -> bool:
        with self.Session() as session:
            return session.query(PostModel.id).filter_by(content_hash=content_hash).first() is not None

    def save_post(self, post: Post) -> None:
        with self.Session() as session:
            session.add(PostModel(link=post.link, content_hash=post.content_hash))
            session.commit()
