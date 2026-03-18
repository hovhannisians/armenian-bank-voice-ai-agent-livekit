from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from .models import RetrievedChunk


def _fts_query(query: str) -> str:
    tokens = re.findall(r"[0-9A-Za-zԱ-Ֆա-ֆ]+", query.lower())
    if not tokens:
        return ""
    return " OR ".join(dict.fromkeys(tokens))


def retrieve_chunks(
    sqlite_path: Path,
    query: str,
    *,
    topic: str | None = None,
    bank_slugs: list[str] | None = None,
    limit: int = 6,
) -> list[RetrievedChunk]:
    match_query = _fts_query(query)
    if not match_query:
        return []

    filters: list[str] = []
    params: list[object] = [match_query]
    if topic:
        filters.append("c.topic = ?")
        params.append(topic)
    if bank_slugs:
        placeholders = ",".join("?" for _ in bank_slugs)
        filters.append(f"c.bank_slug IN ({placeholders})")
        params.extend(bank_slugs)

    where_clause = " AND ".join(filters)
    if where_clause:
        where_clause = " AND " + where_clause

    sql = f"""
        SELECT
            c.id,
            c.bank_slug,
            c.bank_name,
            c.topic,
            c.url,
            c.title,
            c.text,
            bm25(chunks_fts, 10.0, 1.0, 1.0) AS score
        FROM chunks_fts
        JOIN chunks c ON c.id = chunks_fts.rowid
        WHERE chunks_fts MATCH ?
        {where_clause}
        ORDER BY score
        LIMIT ?
    """
    params.append(limit)

    with sqlite3.connect(sqlite_path) as connection:
        rows = connection.execute(sql, params).fetchall()

    return [
        RetrievedChunk(
            chunk_id=row[0],
            bank_slug=row[1],
            bank_name=row[2],
            topic=row[3],
            url=row[4],
            title=row[5],
            text=row[6],
            score=float(row[7]),
        )
        for row in rows
    ]

