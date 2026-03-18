from __future__ import annotations

from pathlib import Path

import yaml

from .models import BankConfig, SourceConfig


def load_bank_configs(path: Path) -> list[BankConfig]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    banks: list[BankConfig] = []
    for bank in raw.get("banks", []):
        sources = [SourceConfig(**source) for source in bank.get("sources", [])]
        banks.append(
            BankConfig(
                slug=bank["slug"],
                display_name=bank["display_name"],
                country=bank["country"],
                domain=bank["domain"],
                bank_aliases=list(bank.get("bank_aliases", [])),
                sources=sources,
            )
        )
    return banks

