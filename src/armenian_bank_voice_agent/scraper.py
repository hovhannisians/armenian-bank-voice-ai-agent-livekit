from __future__ import annotations

import asyncio
import re
from pathlib import Path

import httpx
import orjson
import trafilatura
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from .bank_sources import load_bank_configs
from .models import BankConfig, ScrapedDocument, SourceConfig
from .settings import Settings


def _normalize_whitespace(value: str) -> str:
    cleaned = re.sub(r"\s+", " ", value)
    return cleaned.strip()


def _extract_text_from_html(html: str) -> str:
    extracted = trafilatura.extract(
        html,
        include_comments=False,
        include_links=True,
        output_format="txt",
        favor_precision=True,
    )
    if extracted:
        return _normalize_whitespace(extracted)

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return _normalize_whitespace(soup.get_text(separator=" "))


@retry(wait=wait_exponential(min=1, max=8), stop=stop_after_attempt(3))
async def _fetch_html(client: httpx.AsyncClient, url: str) -> str:
    response = await client.get(url, follow_redirects=True, timeout=45.0)
    response.raise_for_status()
    return response.text


async def _fetch_rendered_html(url: str, headless: bool) -> str:
    from playwright.async_api import async_playwright

    async with async_playwright() as playwright:
        try:
            browser = await playwright.chromium.launch(headless=headless)
        except Exception:
            # Some local Playwright installs only have the full Chromium binary.
            browser = await playwright.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle", timeout=90_000)
        await page.wait_for_timeout(1_500)
        html = await page.content()
        await browser.close()
        return html


async def scrape_source(
    client: httpx.AsyncClient,
    bank: BankConfig,
    source: SourceConfig,
    headless: bool,
) -> ScrapedDocument:
    html = (
        await _fetch_rendered_html(source.url, headless=headless)
        if source.render_js
        else await _fetch_html(client, source.url)
    )
    text = _extract_text_from_html(html)
    return ScrapedDocument(
        bank_slug=bank.slug,
        bank_name=bank.display_name,
        topic=source.topic,
        url=source.url,
        title=source.title,
        language=source.language,
        text=text,
        metadata={
            "domain": bank.domain,
            "render_js": source.render_js,
        },
    )


async def scrape_all(settings: Settings) -> list[ScrapedDocument]:
    banks = load_bank_configs(settings.banks_config)
    async with httpx.AsyncClient(headers={"User-Agent": "ArmenianBankVoiceAgent/0.1"}) as client:
        tasks = [
            scrape_source(client, bank, source, settings.browser_headless)
            for bank in banks
            for source in bank.sources
        ]
        return await asyncio.gather(*tasks)


def write_documents(path: Path, documents: list[ScrapedDocument]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        for document in documents:
            handle.write(
                orjson.dumps(
                    {
                        "bank_slug": document.bank_slug,
                        "bank_name": document.bank_name,
                        "topic": document.topic,
                        "url": document.url,
                        "title": document.title,
                        "language": document.language,
                        "text": document.text,
                        "metadata": document.metadata,
                    }
                )
            )
            handle.write(b"\n")


def read_documents(path: Path) -> list[ScrapedDocument]:
    documents: list[ScrapedDocument] = []
    for line in path.read_bytes().splitlines():
        row = orjson.loads(line)
        documents.append(ScrapedDocument(**row))
    return documents
