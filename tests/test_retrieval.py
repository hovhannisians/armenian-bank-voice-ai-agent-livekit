from pathlib import Path

from armenian_bank_voice_agent.ingest import build_sqlite_index
from armenian_bank_voice_agent.models import ScrapedDocument
from armenian_bank_voice_agent.retrieval import retrieve_chunks
from armenian_bank_voice_agent.settings import Settings


def test_retrieve_chunks_filters_by_topic(tmp_path: Path) -> None:
    sqlite_path = tmp_path / "knowledge.db"
    settings = Settings(
        BANK_AGENT_SQLITE_PATH=sqlite_path,
        BANK_AGENT_DATA_DIR=tmp_path,
        BANK_AGENT_BANKS_CONFIG=tmp_path / "banks.yaml",
        BANK_AGENT_SCRAPED_JSONL=tmp_path / "docs.jsonl",
    )
    documents = [
        ScrapedDocument(
            bank_slug="mellat",
            bank_name="Mellat Bank",
            topic="credits",
            url="https://example.com/credits",
            title="Credits",
            language="hy",
            text="Արագ սպառողական վարկ մինչև 3.000.000 դրամ և 14 տոկոսադրույք։",
        ),
        ScrapedDocument(
            bank_slug="mellat",
            bank_name="Mellat Bank",
            topic="deposits",
            url="https://example.com/deposits",
            title="Deposits",
            language="hy",
            text="Ժամկետային ավանդի նվազագույն գումարը 300,000 դրամ է։",
        ),
    ]
    build_sqlite_index(settings, documents)

    results = retrieve_chunks(sqlite_path, "վարկ տոկոսադրույք", topic="credits")
    assert results
    assert all(chunk.topic == "credits" for chunk in results)
