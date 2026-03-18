from __future__ import annotations

from .bank_sources import load_bank_configs
from .guardrails import detect_banks, detect_topic, is_greeting, mentions_out_of_scope_topic
from .llm import REFUSAL_TEXT, GroundedAnswerService
from .models import AnswerResult
from .retrieval import retrieve_chunks
from .settings import Settings


class BankSupportService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.bank_configs = load_bank_configs(settings.banks_config)
        self.answer_service = GroundedAnswerService(settings) if settings.openai_api_key else None

    def answer(self, query: str) -> AnswerResult:
        if is_greeting(query):
            return AnswerResult(
                answer_hy=(
                    "Բարև։ Կարող եմ օգնել միայն վարկերի, ավանդների և մասնաճյուղերի հասցեների թեմաներով "
                    "Mellat Bank, ACBA Bank և IDBank բանկերի պաշտոնական կայքերի տվյալներով։"
                ),
                refused=False,
                reason="greeting",
            )

        topic = detect_topic(query)
        if topic is None or mentions_out_of_scope_topic(query):
            return AnswerResult(
                answer_hy=REFUSAL_TEXT,
                refused=True,
                reason="out_of_scope",
            )

        banks = detect_banks(query, self.bank_configs)
        chunks = retrieve_chunks(
            self.settings.sqlite_path,
            query,
            topic=topic,
            bank_slugs=banks or None,
            limit=self.settings.max_chunks_per_answer,
        )
        if not self.answer_service:
            citations = [chunk.url for chunk in chunks]
            if not chunks:
                return AnswerResult(answer_hy=REFUSAL_TEXT, refused=True, reason="missing_api_key")
            snippet = chunks[0].text[:400]
            return AnswerResult(
                answer_hy=f"OpenAI API բանալին սահմանված չէ։ Մոտակա աղբյուրի կտորը՝ {snippet}\nԱղբյուր՝ {chunks[0].url}",
                refused=False,
                reason="preview_only",
                topic=topic,
                banks=banks,
                citations=citations,
            )

        return self.answer_service.answer_from_chunks(query, chunks, topic=topic, banks=banks)

