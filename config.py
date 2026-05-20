import os
from dataclasses import dataclass
from typing import Dict, List

from dotenv import load_dotenv


load_dotenv()


def _bool_env(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    return int(value)


@dataclass(frozen=True)
class PageConfig:
    key: str
    page_id: str
    access_token: str


class Settings:
    graph_api_version: str = os.getenv("GRAPH_API_VERSION", "v20.0")
    base_url: str = f"https://graph.facebook.com/{graph_api_version}"
    meta_app_secret: str = os.getenv("META_APP_SECRET", "")
    webhook_verify_token: str = os.getenv("WEBHOOK_VERIFY_TOKEN", "change-me")
    dry_run: bool = _bool_env("DRY_RUN", True)

    flask_host: str = os.getenv("FLASK_HOST", "0.0.0.0")
    flask_port: int = _int_env("FLASK_PORT", 5000)

    comment_poll_minutes: int = _int_env("COMMENT_POLL_MINUTES", 5)
    schedule_tick_seconds: int = _int_env("SCHEDULE_TICK_SECONDS", 30)
    max_posts_per_page: int = _int_env("MAX_POSTS_PER_PAGE", 10)

    data_dir: str = os.getenv("DATA_DIR", "data")
    logs_dir: str = os.getenv("LOGS_DIR", "logs")
    database_path: str = os.getenv("DATABASE_PATH", os.path.join(data_dir, "bot.db"))
    scheduled_posts_path: str = os.getenv(
        "SCHEDULED_POSTS_PATH", os.path.join(data_dir, "scheduled_posts.json")
    )

    @staticmethod
    def pages() -> Dict[str, PageConfig]:
        keys = [
            key.strip()
            for key in os.getenv("PAGE_KEYS", "").split(",")
            if key.strip()
        ]
        pages: Dict[str, PageConfig] = {}
        for key in keys:
            page_id = os.getenv(f"{key}_ID", "").strip()
            token = os.getenv(f"{key}_ACCESS_TOKEN", "").strip()
            if page_id and token:
                pages[key] = PageConfig(key=key, page_id=page_id, access_token=token)
        return pages

    @staticmethod
    def page_keys() -> List[str]:
        return list(Settings.pages().keys())


settings = Settings()
