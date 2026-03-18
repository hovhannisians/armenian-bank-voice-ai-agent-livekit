from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from .models import ScrapedDocument
from .settings import Settings


def _chunk_text(text: str, size: int, overlap: int) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(len(normalized), start + size)
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break
        start = max(end - overlap, 0)
    return chunks


def build_sqlite_index(settings: Settings, documents: list[ScrapedDocument]) -> Path:
    settings.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(settings.sqlite_path) as connection:
        connection.execute("PRAGMA journal_mode=WAL;")
        connection.executescript(
            """
            DROP TABLE IF EXISTS chunks;
            DROP TABLE IF EXISTS chunks_fts;
            CREATE TABLE chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bank_slug TEXT NOT NULL,
                bank_name TEXT NOT NULL,
                topic TEXT NOT NULL,
                url TEXT NOT NULL,
                title TEXT NOT NULL,
                language TEXT NOT NULL,
                text TEXT NOT NULL
            );
            CREATE VIRTUAL TABLE chunks_fts USING fts5(
                text,
                bank_slug UNINDEXED,
                topic UNINDEXED,
                content='chunks',
                content_rowid='id'
            );
            """
        )
        for document in documents:
            for chunk in _chunk_text(
                document.text,
                size=settings.chunk_size_chars,
                overlap=settings.chunk_overlap_chars,
            ):
                cursor = connection.execute(
                    """
                    INSERT INTO chunks (bank_slug, bank_name, topic, url, title, language, text)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document.bank_slug,
                        document.bank_name,
                        document.topic,
                        document.url,
                        document.title,
                        document.language,
                        chunk,
                    ),
                )
                rowid = cursor.lastrowid
                connection.execute(
                    "INSERT INTO chunks_fts(rowid, text, bank_slug, topic) VALUES (?, ?, ?, ?)",
                    (rowid, chunk, document.bank_slug, document.topic),
                )
        connection.commit()
    return settings.sqlite_path

