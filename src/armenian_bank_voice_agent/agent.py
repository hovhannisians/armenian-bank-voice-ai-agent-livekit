from __future__ import annotations

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentSession, AgentServer, JobContext, RunContext, function_tool
from livekit.plugins import google, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from .service import BankSupportService
from .settings import settings

load_dotenv()


class ArmenianBankAgent(Agent):
    def __init__(self, service: BankSupportService):
        self._service = service
        super().__init__(
            instructions=(
                "Դու հայկական բանկերի ձայնային աջակցության գործակալ ես։ "
                "Ոչ մի բանկային հարցի մի պատասխանիր հիշողությամբ։ "
                "Յուրաքանչյուր բովանդակային հարցի համար նախ կանչիր answer_bank_question գործիքը, "
                "հետո օգտագործողին փոխանցիր դրա պատասխանը առանց նոր փաստեր ավելացնելու։ "
                "Պատասխանները թող լինեն հայերեն և կարճ։"
            ),
        )

    @function_tool()
    async def answer_bank_question(self, context: RunContext, question: str) -> str:
        """Answer a bank-support question using only grounded website data."""
        return self._service.answer(question).answer_hy


server = AgentServer()


@server.rtc_session(agent_name="armenian-bank-support-agent")
async def entrypoint(ctx: JobContext) -> None:
    service = BankSupportService(settings)
    session = AgentSession(
        stt=google.STT(model=settings.google_stt_model),
        llm=google.LLM(model=settings.gemini_answer_model),
        tts=google.beta.GeminiTTS(
            model=settings.gemini_tts_model,
            voice_name=settings.gemini_tts_voice,
            instructions="Խոսի՛ր բնական, քաղաքավարի և հստակ հայերենով։",
        ),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )
    await session.start(room=ctx.room, agent=ArmenianBankAgent(service))
    await session.generate_reply(
        instructions=(
            "Բարևիր օգտվողին և ասա, որ կարող ես օգնել միայն վարկերի, ավանդների "
            "և մասնաճյուղերի հասցեների թեմաներով՝ Mellat Bank, ACBA Bank և IDBank բանկերի պաշտոնական կայքերի տվյալներով։"
        )
    )


def run() -> None:
    agents.cli.run_app(server)


if __name__ == "__main__":
    run()
