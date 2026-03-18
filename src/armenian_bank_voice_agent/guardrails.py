from __future__ import annotations

import re

from .models import BankConfig

TOPIC_KEYWORDS = {
    "credits": {
        "credit",
        "credits",
        "loan",
        "loans",
        "mortgage",
        "overdraft",
        "վարկ",
        "վարկեր",
        "հիփոթեք",
        "սպառողական",
        "օվերդրաֆտ",
    },
    "deposits": {
        "deposit",
        "deposits",
        "saving",
        "savings",
        "term deposit",
        "ավանդ",
        "ավանդներ",
        "խնայող",
        "ժամկետային",
    },
    "branch_locations": {
        "branch",
        "branches",
        "atm",
        "address",
        "location",
        "office",
        "filial",
        "մասնաճյուղ",
        "մասնաճյուղեր",
        "հասցե",
        "որտեղ",
        "տեղակայ",
        "բանկոմատ",
    },
}

OUT_OF_SCOPE_KEYWORDS = {
    "card",
    "cards",
    "transfer",
    "payment",
    "swift",
    "iban",
    "exchange",
    "rate",
    "app",
    "mobile banking",
    "քարտ",
    "քարտեր",
    "փոխանց",
    "վճար",
    "փոխարժեք",
    "հավելված",
}

GREETING_KEYWORDS = {"hi", "hello", "barev", "բարև", "ողջույն", "hello there"}


def normalize_query(query: str) -> str:
    return re.sub(r"\s+", " ", query.lower()).strip()


def detect_topic(query: str) -> str | None:
    normalized = normalize_query(query)
    scores = {
        topic: sum(1 for keyword in keywords if keyword in normalized)
        for topic, keywords in TOPIC_KEYWORDS.items()
    }
    topic, score = max(scores.items(), key=lambda item: item[1])
    return topic if score > 0 else None


def is_greeting(query: str) -> bool:
    normalized = normalize_query(query)
    return any(keyword in normalized for keyword in GREETING_KEYWORDS)


def mentions_out_of_scope_topic(query: str) -> bool:
    normalized = normalize_query(query)
    return any(keyword in normalized for keyword in OUT_OF_SCOPE_KEYWORDS)


def detect_banks(query: str, bank_configs: list[BankConfig]) -> list[str]:
    normalized = normalize_query(query)
    matches: list[str] = []
    for bank in bank_configs:
        aliases = set(bank.bank_aliases) | {bank.slug.lower(), bank.display_name.lower()}
        if any(alias.lower() in normalized for alias in aliases):
            matches.append(bank.slug)
    return matches

