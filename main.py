import argparse
import logging
import threading

from flask import Flask, jsonify

from bot import FacebookPageBot
from config import settings
from logger_config import setup_logging
from scheduler_service import run_scheduler_forever
from webhook import create_webhook_blueprint


logger = logging.getLogger(__name__)


def create_app(bot: FacebookPageBot) -> Flask:
    app = Flask(__name__)
    app.register_blueprint(create_webhook_blueprint(bot))

    @app.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "dry_run": settings.dry_run,
                "pages": list(bot.pages.keys()),
            }
        )

    return app


def run_server(with_scheduler: bool = True) -> None:
    setup_logging()
    bot = FacebookPageBot()
    if not bot.pages:
        logger.warning("No pages configured. Check PAGE_KEYS and page tokens in .env")

    if with_scheduler:
        threading.Thread(target=run_scheduler_forever, args=(bot,), daemon=True).start()

    app = create_app(bot)
    app.run(host=settings.flask_host, port=settings.flask_port)


def publish_command(page_key: str, message: str, link: str | None) -> None:
    setup_logging()
    bot = FacebookPageBot()
    result = bot.publish(page_key, message, link)
    logger.info("Publish result: %s", result)


def share_command(page_key: str, post_url: str, message: str) -> None:
    setup_logging()
    bot = FacebookPageBot()
    result = bot.share(page_key, post_url, message)
    logger.info("Share result: %s", result)


def scan_command() -> None:
    setup_logging()
    bot = FacebookPageBot()
    bot.scan_all_pages()


def main() -> None:
    parser = argparse.ArgumentParser(description="Robot Facebook Pages via Meta Graph API")
    subparsers = parser.add_subparsers(dest="command")

    serve = subparsers.add_parser("serve", help="Start Flask + scheduler")
    serve.add_argument("--no-scheduler", action="store_true")

    publish = subparsers.add_parser("publish", help="Publish a Page post")
    publish.add_argument("--page", required=True)
    publish.add_argument("--message", required=True)
    publish.add_argument("--link")

    share = subparsers.add_parser("share", help="Share a URL as a Page post")
    share.add_argument("--page", required=True)
    share.add_argument("--url", required=True)
    share.add_argument("--message", default="")

    subparsers.add_parser("scan-comments", help="Scan recent posts and reply to comments")

    args = parser.parse_args()
    if args.command == "publish":
        publish_command(args.page, args.message, args.link)
    elif args.command == "share":
        share_command(args.page, args.url, args.message)
    elif args.command == "scan-comments":
        scan_command()
    else:
        run_server(with_scheduler=not getattr(args, "no_scheduler", False))


if __name__ == "__main__":
    main()
