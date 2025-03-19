"""
Client for the codename-generator API.
Generates unique callsigns within the telegram namespace.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import aiohttp

from bot.config import settings

STYLES = ["military", "nature", "abstract", "cosmic"]

STYLE_LABELS = {
    "military": "⚔️  Military",
    "nature":   "🌿 Nature",
    "abstract": "🔮 Abstract",
    "cosmic":   "🌌 Cosmic",
}


@dataclass
class GeneratedCallsign:
    value: str
    style: str
    language: str
    word_count: int
    namespace: str
    codename_id: int


class CodenameAPIError(Exception):
    pass


async def generate_callsign(
    style: str = "military",
    language: str = "en",
    word_count: int = 2,
    namespace: Optional[str] = None,
) -> GeneratedCallsign:
    ns = namespace or settings.default_namespace
    payload = {
        "count": 1,
        "style": style,
        "language": language,
        "word_count": word_count,
        "separator": "space",
        "namespace": ns,
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{settings.codename_api_url}/generate",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=8),
        ) as resp:
            if resp.status not in (200, 201):
                text = await resp.text()
                raise CodenameAPIError(f"API returned {resp.status}: {text[:200]}")
            data = await resp.json()

    return GeneratedCallsign(
        value=data["codenames"][0],
        style=data["style"],
        language=data["language"],
        word_count=word_count,
        namespace=data["namespace"],
        codename_id=data["ids"][0],
    )


async def get_api_summary() -> dict:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{settings.codename_api_url}/stats/summary",
            timeout=aiohttp.ClientTimeout(total=5),
        ) as resp:
            if resp.status != 200:
                raise CodenameAPIError(f"Summary failed: {resp.status}")
            return await resp.json()
