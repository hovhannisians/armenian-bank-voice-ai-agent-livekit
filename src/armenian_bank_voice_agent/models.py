from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class SourceConfig:
    topic: str
    url: str
    title: str
    language: str = "hy"
    render_js: bool = False


@dataclass(slots=True)
class BankConfig:
    slug: str
    display_name: str
    country: str
    domain: str
    bank_aliases: list[str] = field(default_factory=list)
    sources: list[SourceConfig] = field(default_factory=list)


@dataclass(slots=True)
class ScrapedDocument:
    bank_slug: str
    bank_name: str
    topic: str
    url: str
    title: str
    language: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: int
    bank_slug: str
    bank_name: str
    topic: str
    url: str
    title: str
    text: str
    score: float


@dataclass(slots=True)
class AnswerResult:
    answer_hy: str
    refused: bool
    reason: str
    topic: str | None = None
    banks: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)

