import hashlib
import hmac
import logging
from typing import Optional

from flask import Blueprint, abort, jsonify, request

from bot import FacebookPageBot
from config import settings


logger = logging.getLogger(__name__)


def create_webhook_blueprint(bot: FacebookPageBot) -> Blueprint:
    blueprint = Blueprint("webhook", __name__)

    @blueprint.route("/webhook", methods=["GET"])
    def verify_webhook():
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == settings.webhook_verify_token:
            return challenge or "", 200
        abort(403)

    @blueprint.route("/webhook", methods=["POST"])
    def receive_webhook():
        if not _valid_signature(request.get_data(), request.headers.get("X-Hub-Signature-256")):
            abort(403)

        payload = request.get_json(silent=True) or {}
        logger.info("Webhook received: %s", payload)
        _handle_payload(bot, payload)
        return jsonify({"status": "ok"})

    return blueprint


def _valid_signature(raw_body: bytes, signature_header: Optional[str]) -> bool:
    if not settings.meta_app_secret:
        logger.warning("META_APP_SECRET not set; webhook signature was not verified")
        return True
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    expected = hmac.new(
        settings.meta_app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    received = signature_header.split("=", 1)[1]
    return hmac.compare_digest(expected, received)


def _handle_payload(bot: FacebookPageBot, payload: dict) -> None:
    for entry in payload.get("entry", []):
        page_id = str(entry.get("id", ""))
        page_key = _find_page_key(bot, page_id)
        if not page_key:
            continue

        for change in entry.get("changes", []):
            value = change.get("value", {})
            if value.get("item") != "comment":
                continue
            comment_id = value.get("comment_id")
            post_id = value.get("post_id")
            message = value.get("message", "")
            if comment_id and post_id and message:
                bot.handle_comment(
                    page_key,
                    post_id,
                    {
                        "id": comment_id,
                        "message": message,
                        "from": {"id": value.get("sender_id")},
                    },
                )


def _find_page_key(bot: FacebookPageBot, page_id: str) -> Optional[str]:
    for key, page in bot.pages.items():
        if page.page_id == page_id:
            return key
    return None
