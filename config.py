from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    telegram_bot_token: str
    proxy_url: str
    check_interval_minutes: int
    db_url: str = "sqlite:////app/data/rss_bot.db"

    class Config:
        env_file = ".env"


settings = Settings()
