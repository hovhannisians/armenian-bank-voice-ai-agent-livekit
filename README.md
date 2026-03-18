# Armenian Voice AI Support Agent

Self-hosted LiveKit voice agent for Armenian bank support, grounded only on official bank website content for three allowed topics:

- Credits
- Deposits
- Branch locations

The implementation currently ingests official pages from:

- Mellat Bank (`mellatbank.am`)
- ACBA Bank (`acba.am`)
- IDBank (`idbank.am`)

## Architecture

The system is split into four layers:

1. `scraper`
   Pulls a configurable list of official bank pages from [`config/banks.yaml`](./config/banks.yaml). Static pages are fetched with `httpx`; JS-heavy pages such as Mellat are rendered with Playwright. This makes the ingestion path scalable bank-by-bank without changing core logic.
2. `ingestion + retrieval`
   Extracted text is chunked and stored in SQLite with FTS5 full-text search. I intentionally used lexical retrieval instead of embeddings so the knowledge path stays transparent, cheap, and easy to inspect. The tradeoff is lower semantic recall than vector search, but it is enough for a bounded three-topic domain and simpler to audit.
3. `guardrails`
   Topic classification is deterministic. If a user asks about cards, transfers, FX, mobile banking, or anything outside credits, deposits, or branch locations, the agent refuses. If retrieval returns no grounded evidence, the agent refuses instead of improvising.
4. `voice runtime`
   A LiveKit Agents worker joins a self-hosted LiveKit room, transcribes Armenian speech, calls the retrieval-backed answer path, and speaks the grounded result back in Armenian.

## Why These Model Choices

I used OpenAI models because they fit the latency/cost target and integrate directly with LiveKit’s OpenAI plugins:

- STT: `gpt-4o-transcribe`
  Good streaming transcription quality and straightforward LiveKit integration for Armenian voice input.
- LLM: `gpt-4.1-nano`
  Chosen for low cost and low latency in a tightly scoped retrieval-grounded workflow. The model is not expected to reason from broad world knowledge; it only reformulates retrieved bank facts into concise Armenian answers.
- TTS: `gpt-4o-mini-tts`
  Low-latency TTS with controllable style instructions and direct LiveKit plugin support.

I did not hard-wire the entire scraped corpus into the system prompt on every turn. That approach scales poorly, increases prompt noise, makes updates expensive, and weakens source control. Retrieval keeps the prompt small and auditable while still enforcing strict grounding.

I also did not include unsupported benchmark claims comparing `gpt-4.1-nano` to unrelated fine-tuned models. The README only makes claims that are directly justified by the implementation goals here: cost, latency, integration simplicity, and bounded-domain grounding.

## Repository Layout

```text
.
├── config/banks.yaml
├── docker-compose.yml
├── ops/livekit.yaml
├── src/armenian_bank_voice_agent/
│   ├── agent.py
│   ├── bank_sources.py
│   ├── cli.py
│   ├── guardrails.py
│   ├── ingest.py
│   ├── llm.py
│   ├── retrieval.py
│   ├── scraper.py
│   ├── service.py
│   └── settings.py
└── tests/
```

## Setup

### 1. Prerequisites

- Docker
- Python 3.11
- OpenAI API key

### 2. Install Python dependencies

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e ".[dev]"
python -m playwright install chromium
```

### 3. Configure environment

```bash
cp .env.example .env
```

Fill in `OPENAI_API_KEY`. The default LiveKit values are already configured for local development:

- `LIVEKIT_URL=ws://localhost:7880`
- `LIVEKIT_API_KEY=devkey`
- `LIVEKIT_API_SECRET=secret`

### 4. Start self-hosted LiveKit

```bash
docker compose up -d
```

This uses the open-source `livekit-server` image and the local config in [`ops/livekit.yaml`](./ops/livekit.yaml). No LiveKit Cloud dependency is used.

### 5. Scrape and index the bank sites

```bash
bank-agent scrape
bank-agent index
```

Artifacts will be written into `./data/`.

### 6. Run the LiveKit worker

```bash
bank-agent-worker dev
```

If your local `livekit-agents` CLI expects a slightly different invocation, the fallback is:

```bash
python -m armenian_bank_voice_agent.agent dev
```

## Local Text-Only Verification

Before testing voice, verify the grounding path:

```bash
bank-agent query "Մելլաթ բանկում ժամկետային ավանդի նվազագույն գումարը որքան է"
bank-agent query "ACBA-ի մասնաճյուղերը որտեղ են"
bank-agent query "IDBank-ի քարտերի մասին ասա"
```

Expected behavior:

- Deposit / credit / branch questions: grounded answer with source URLs
- Out-of-scope questions: refusal

## Scalability Notes

To add more banks later:

1. Add a new bank block to [`config/banks.yaml`](./config/banks.yaml)
2. List only the official pages you want in scope
3. Mark `render_js: true` for SPA pages
4. Re-run `bank-agent scrape && bank-agent index`

No retrieval logic changes are required.

## Guardrail Strategy

- Only three topics are allowed.
- Answers are generated only from retrieved chunks.
- If topic detection fails, the system refuses.
- If retrieval does not find enough evidence, the system refuses.
- The LiveKit agent is instructed to call the grounded answer tool before responding to any substantive question.

## Testing

```bash
pytest
```

## GitHub Repository

This workspace contains the full project code, but I have not published it from this environment. If you want a public or private GitHub repository link, push this directory to GitHub and invite `HaykTarkhanyan` if you choose a private repository.
