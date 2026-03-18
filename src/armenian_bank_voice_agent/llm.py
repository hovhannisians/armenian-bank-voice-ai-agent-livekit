from __future__ import annotations

from textwrap import dedent

from openai import OpenAI

from .models import AnswerResult, RetrievedChunk
from .settings import Settings


REFUSAL_TEXT = (
    "Կարող եմ պատասխանել միայն վարկերի, ավանդների և մասնաճյուղերի հասցեների մասին հարցերին, "
    "և միայն այն տեղեկությամբ, որը ներբեռնված է ընտրված բանկերի պաշտոնական կայքերից։"
)


class GroundedAnswerService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = OpenAI(api_key=settings.openai_api_key)

    def answer_from_chunks(
        self,
        query: str,
        chunks: list[RetrievedChunk],
        *,
        topic: str | None,
        banks: list[str],
    ) -> AnswerResult:
        if not chunks:
            return AnswerResult(
                answer_hy=REFUSAL_TEXT,
                refused=True,
                reason="no_grounding",
                topic=topic,
                banks=banks,
                citations=[],
            )

        citations = [chunk.url for chunk in chunks]
        context_lines = []
        for index, chunk in enumerate(chunks, start=1):
            context_lines.append(
                dedent(
                    f"""
                    [Source {index}]
                    bank: {chunk.bank_name}
                    topic: {chunk.topic}
                    url: {chunk.url}
                    title: {chunk.title}
                    text: {chunk.text}
                    """
                ).strip()
            )
        context_blob = "\n\n".join(context_lines)

        response = self.client.responses.create(
            model=self.settings.openai_answer_model,
            input=[
                {
                    "role": "system",
                    "content": (
                        "Դու հայկական բանկերի ձայնային աջակցության գործակալ ես։ "
                        "Պատասխանիր միայն տրված աղբյուրների վրա հիմնվելով։ "
                        "Եթե հարցը դուրս է վարկեր, ավանդներ կամ մասնաճյուղերի հասցեներ թեմաներից, հրաժարվիր։ "
                        "Եթե աղբյուրներում բավարար տվյալ չկա, բացահայտ ասա, որ տվյալներ չկան։ "
                        "Պատասխանը տուր հայերեն, կարճ, ճշգրիտ, և վերջում ավելացրու 1-3 հղման URL։"
                    ),
                },
                {
                    "role": "user",
                    "content": f"Հարցը՝ {query}\n\nԱղբյուրներ՝\n{context_blob}",
                },
            ],
            max_output_tokens=300,
        )
        answer_text = response.output_text.strip()
        return AnswerResult(
            answer_hy=answer_text,
            refused=False,
            reason="grounded_answer",
            topic=topic,
            banks=banks,
            citations=citations,
        )

