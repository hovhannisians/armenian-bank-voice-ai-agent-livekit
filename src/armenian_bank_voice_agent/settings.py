from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    livekit_url: str = Field(default="ws://localhost:7880", alias="LIVEKIT_URL")
    livekit_api_key: str = Field(default="devkey", alias="LIVEKIT_API_KEY")
    livekit_api_secret: str = Field(default="secret", alias="LIVEKIT_API_SECRET")
    gemini_api_key: str | None = Field(default=None, alias="GEMINI_API_KEY")

    data_dir: Path = Field(default=Path("./data"), alias="BANK_AGENT_DATA_DIR")
    banks_config: Path = Field(default=Path("./config/banks.yaml"), alias="BANK_AGENT_BANKS_CONFIG")
    sqlite_path: Path = Field(default=Path("./data/bank_knowledge.db"), alias="BANK_AGENT_SQLITE_PATH")
    scraped_jsonl: Path = Field(default=Path("./data/scraped_documents.jsonl"), alias="BANK_AGENT_SCRAPED_JSONL")

    gemini_answer_model: str = Field(default="gemini-2.5-flash", alias="BANK_AGENT_GEMINI_ANSWER_MODEL")
    google_stt_model: str = Field(default="chirp", alias="BANK_AGENT_GOOGLE_STT_MODEL")
    gemini_tts_model: str = Field(default="gemini-2.5-flash-preview-tts", alias="BANK_AGENT_GEMINI_TTS_MODEL")
    gemini_tts_voice: str = Field(default="Kore", alias="BANK_AGENT_GEMINI_TTS_VOICE")
    browser_headless: bool = Field(default=True, alias="BANK_AGENT_BROWSER_HEADLESS")

    max_chunks_per_answer: int = 6
    chunk_size_chars: int = 1400
    chunk_overlap_chars: int = 200


settings = Settings()
