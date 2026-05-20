import logging
from typing import Any, Dict, Iterable, Optional

import requests

from config import PageConfig, settings


logger = logging.getLogger(__name__)


class MetaApiError(RuntimeError):
    pass


class MetaGraphApi:
    def __init__(self, page: PageConfig) -> None:
        self.page = page

    def _url(self, path: str) -> str:
        return f"{settings.base_url}/{path.lstrip('/')}"

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        params = dict(params or {})
        params["access_token"] = self.page.access_token

        response = requests.request(
            method=method,
            url=self._url(path),
            params=params,
            data=data,
            timeout=30,
        )
        payload = response.json() if response.content else {}
        if response.status_code >= 400:
            logger.error("Meta API error %s: %s", response.status_code, payload)
            raise MetaApiError(str(payload))
        return payload

    def publish_post(
        self,
        message: str,
        link: Optional[str] = None,
        published: bool = True,
        scheduled_publish_time: Optional[int] = None,
    ) -> Dict[str, Any]:
        data: Dict[str, Any] = {"message": message, "published": str(published).lower()}
        if link:
            data["link"] = link
        if scheduled_publish_time:
            data["scheduled_publish_time"] = scheduled_publish_time
            data["published"] = "false"

        if settings.dry_run:
            logger.info("[DRY_RUN] Publish on %s: %s", self.page.key, data)
            return {"id": "dry_run_post_id", "dry_run": True}

        return self._request("POST", f"{self.page.page_id}/feed", data=data)

    def share_post(self, post_url: str, message: str = "") -> Dict[str, Any]:
        # Graph API Page sharing is handled as a Page feed post with a link.
        return self.publish_post(message=message, link=post_url)

    def list_page_posts(self, limit: int = 10) -> Iterable[Dict[str, Any]]:
        payload = self._request(
            "GET",
            f"{self.page.page_id}/posts",
            params={
                "limit": limit,
                "fields": "id,message,created_time,permalink_url",
            },
        )
        return payload.get("data", [])

    def list_comments(self, post_id: str, limit: int = 50) -> Iterable[Dict[str, Any]]:
        payload = self._request(
            "GET",
            f"{post_id}/comments",
            params={
                "limit": limit,
                "filter": "stream",
                "fields": "id,message,from,created_time,parent",
            },
        )
        return payload.get("data", [])

    def reply_to_comment(self, comment_id: str, message: str) -> Dict[str, Any]:
        if settings.dry_run:
            logger.info("[DRY_RUN] Reply to %s: %s", comment_id, message)
            return {"id": "dry_run_comment_reply_id", "dry_run": True}

        return self._request("POST", f"{comment_id}/comments", data={"message": message})
