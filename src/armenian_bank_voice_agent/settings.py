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
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")

    data_dir: Path = Field(default=Path("./data"), alias="BANK_AGENT_DATA_DIR")
    banks_config: Path = Field(default=Path("./config/banks.yaml"), alias="BANK_AGENT_BANKS_CONFIG")
    sqlite_path: Path = Field(default=Path("./data/bank_knowledge.db"), alias="BANK_AGENT_SQLITE_PATH")
    scraped_jsonl: Path = Field(default=Path("./data/scraped_documents.jsonl"), alias="BANK_AGENT_SCRAPED_JSONL")

    openai_answer_model: str = Field(default="gpt-4.1-nano", alias="BANK_AGENT_OPENAI_ANSWER_MODEL")
    openai_stt_model: str = Field(default="gpt-4o-transcribe", alias="BANK_AGENT_OPENAI_STT_MODEL")
    openai_tts_model: str = Field(default="gpt-4o-mini-tts", alias="BANK_AGENT_OPENAI_TTS_MODEL")
    openai_tts_voice: str = Field(default="ash", alias="BANK_AGENT_OPENAI_TTS_VOICE")
    browser_headless: bool = Field(default=True, alias="BANK_AGENT_BROWSER_HEADLESS")

    max_chunks_per_answer: int = 6
    chunk_size_chars: int = 1400
    chunk_overlap_chars: int = 200


settings = Settings()

