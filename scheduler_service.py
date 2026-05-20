import json
import logging
import os
import time
from datetime import datetime, timezone
from typing import Any, Dict, List

import schedule

from bot import FacebookPageBot
from config import settings


logger = logging.getLogger(__name__)


def _load_scheduled_posts() -> List[Dict[str, Any]]:
    os.makedirs(os.path.dirname(settings.scheduled_posts_path), exist_ok=True)
    if not os.path.exists(settings.scheduled_posts_path):
        with open(settings.scheduled_posts_path, "w", encoding="utf-8") as file:
            json.dump([], file, indent=2)
        return []
    with open(settings.scheduled_posts_path, "r", encoding="utf-8") as file:
        return json.load(file)


def _save_scheduled_posts(posts: List[Dict[str, Any]]) -> None:
    with open(settings.scheduled_posts_path, "w", encoding="utf-8") as file:
        json.dump(posts, file, indent=2, ensure_ascii=False)


def publish_due_posts(bot: FacebookPageBot) -> None:
    now = datetime.now(timezone.utc)
    posts = _load_scheduled_posts()
    changed = False

    for post in posts:
        if post.get("published"):
            continue
        run_at_raw = post.get("run_at")
        if not run_at_raw:
            logger.warning("Scheduled post without run_at: %s", post)
            continue

        run_at = datetime.fromisoformat(run_at_raw.replace("Z", "+00:00"))
        if run_at > now:
            continue

        result = bot.publish(
            page_key=post["page_key"],
            message=post["message"],
            link=post.get("link"),
        )
        post["published"] = True
        post["published_at"] = now.isoformat()
        post["result"] = result
        changed = True
        logger.info("Published scheduled post: %s", post.get("id", post["page_key"]))

    if changed:
        _save_scheduled_posts(posts)


def configure_jobs(bot: FacebookPageBot) -> None:
    schedule.every(settings.comment_poll_minutes).minutes.do(bot.scan_all_pages)
    schedule.every(settings.schedule_tick_seconds).seconds.do(publish_due_posts, bot)


def run_scheduler_forever(bot: FacebookPageBot) -> None:
    configure_jobs(bot)
    logger.info("Scheduler started")
    while True:
        schedule.run_pending()
        time.sleep(1)
