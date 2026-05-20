import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from config import settings


class Storage:
    def __init__(self, database_path: str = settings.database_path) -> None:
        self.database_path = database_path
        os.makedirs(os.path.dirname(database_path), exist_ok=True)
        self._init_db()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _init_db(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS replied_comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    page_key TEXT NOT NULL,
                    comment_id TEXT NOT NULL,
                    post_id TEXT,
                    keyword TEXT,
                    reply TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(page_key, comment_id)
                )
                """
            )

    def has_replied(self, page_key: str, comment_id: str) -> bool:
        with self.connect() as connection:
            row = connection.execute(
                """
                SELECT 1 FROM replied_comments
                WHERE page_key = ? AND comment_id = ?
                """,
                (page_key, comment_id),
            ).fetchone()
        return row is not None

    def save_reply(
        self,
        page_key: str,
        comment_id: str,
        post_id: str,
        keyword: str,
        reply: str,
    ) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT OR IGNORE INTO replied_comments
                    (page_key, comment_id, post_id, keyword, reply)
                VALUES (?, ?, ?, ?, ?)
                """,
                (page_key, comment_id, post_id, keyword, reply),
            )
