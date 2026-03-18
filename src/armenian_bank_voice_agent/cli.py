from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from .ingest import build_sqlite_index
from .scraper import read_documents, scrape_all, write_documents
from .service import BankSupportService
from .settings import settings


def cmd_scrape() -> None:
    documents = asyncio.run(scrape_all(settings))
    write_documents(settings.scraped_jsonl, documents)
    print(f"Scraped {len(documents)} source documents into {settings.scraped_jsonl}")


def cmd_index() -> None:
    documents = read_documents(settings.scraped_jsonl)
    path = build_sqlite_index(settings, documents)
    print(f"Built SQLite index at {path}")


def cmd_query(question: str) -> None:
    service = BankSupportService(settings)
    result = service.answer(question)
    print(result.answer_hy)


def cmd_paths() -> None:
    for name in ("banks_config", "scraped_jsonl", "sqlite_path"):
        value = getattr(settings, name)
        print(f"{name}={Path(value)}")


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("scrape")
    subparsers.add_parser("index")
    subparsers.add_parser("paths")

    query_parser = subparsers.add_parser("query")
    query_parser.add_argument("question")

    args = parser.parse_args()
    if args.command == "scrape":
        cmd_scrape()
    elif args.command == "index":
        cmd_index()
    elif args.command == "query":
        cmd_query(args.question)
    elif args.command == "paths":
        cmd_paths()

