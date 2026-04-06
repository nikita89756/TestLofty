from datetime import datetime

from pydantic import BaseModel, ConfigDict


class Post(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    link: str
    published_at: datetime
    content_hash: str


class Feed(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    url: str
    chat_id: str
    added_at: datetime
