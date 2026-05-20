import logging
from typing import Dict, Optional

from config import PageConfig, settings
from meta_api import MetaGraphApi, MetaApiError
from responses import build_reply
from storage import Storage


logger = logging.getLogger(__name__)


class FacebookPageBot:
    def __init__(self, pages: Optional[Dict[str, PageConfig]] = None) -> None:
        self.pages = pages if pages is not None else settings.pages()
        self.storage = Storage()

    def api_for(self, page_key: str) -> MetaGraphApi:
        if page_key not in self.pages:
            raise KeyError(f"Page inconnue: {page_key}")
        return MetaGraphApi(self.pages[page_key])

    def publish(self, page_key: str, message: str, link: Optional[str] = None) -> dict:
        logger.info("Publishing post on page=%s", page_key)
        return self.api_for(page_key).publish_post(message=message, link=link)

    def share(self, page_key: str, post_url: str, message: str = "") -> dict:
        logger.info("Sharing post on page=%s url=%s", page_key, post_url)
        return self.api_for(page_key).share_post(post_url=post_url, message=message)

    def scan_all_pages(self) -> None:
        for page_key in self.pages:
            self.scan_page_comments(page_key)

    def scan_page_comments(self, page_key: str) -> None:
        api = self.api_for(page_key)
        try:
            posts = api.list_page_posts(limit=settings.max_posts_per_page)
            for post in posts:
                self.scan_post_comments(page_key, post["id"])
        except MetaApiError:
            logger.exception("Failed to scan comments for page=%s", page_key)

    def scan_post_comments(self, page_key: str, post_id: str) -> None:
        api = self.api_for(page_key)
        for comment in api.list_comments(post_id):
            self.handle_comment(page_key, post_id, comment)

    def handle_comment(self, page_key: str, post_id: str, comment: dict) -> bool:
        comment_id = comment.get("id")
        message = comment.get("message", "")
        author = comment.get("from", {}) or {}
        page_id = self.pages[page_key].page_id

        if not comment_id or not message:
            return False
        if author.get("id") == page_id:
            logger.info("Skipping own page comment=%s", comment_id)
            return False
        if self.storage.has_replied(page_key, comment_id):
            logger.info("Skipping duplicate comment=%s", comment_id)
            return False

        keyword, reply = build_reply(message)
        if not keyword or not reply:
            logger.info("No keyword matched for comment=%s", comment_id)
            return False

        api = self.api_for(page_key)
        api.reply_to_comment(comment_id, reply)
        self.storage.save_reply(page_key, comment_id, post_id, keyword, reply)
        logger.info(
            "Replied to comment=%s page=%s keyword=%s",
            comment_id,
            page_key,
            keyword,
        )
        return True
