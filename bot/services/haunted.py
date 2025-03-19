"""
Client for the haunted-api.
Cross-references a callsign against paranormal incident records.
The "FBI check" — if your codename shows up here, you're already on their radar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import aiohttp

from bot.config import settings


@dataclass
class FBIRecord:
    """A paranormal event record that matched the callsign."""
    event_id: int
    title: str
    classification: str
    location_name: Optional[str]
    occurred_at: str
    witness_count: int
    moon_phase: Optional[str]
    verified: bool
    kinetic: float
    visual: float
    thermal: float
    electronic: float

    @property
    def threat_score(self) -> float:
        return (self.kinetic + self.visual + self.thermal + self.electronic) / 4


@dataclass
class FBICheckResult:
    callsign: str
    found: bool
    records: list[FBIRecord] = field(default_factory=list)
    total_events: int = 0
    total_locations: int = 0

    @property
    def highest_threat(self) -> Optional[FBIRecord]:
        if not self.records:
            return None
        return max(self.records, key=lambda r: r.threat_score)


class HauntedAPIError(Exception):
    pass


async def fbi_check(callsign: str) -> FBICheckResult:
    """
    Search haunted-api events for any mention of the callsign.
    Also fetches summary stats for atmosphere.
    """
    async with aiohttp.ClientSession() as session:
        # Search events — we look for title matches
        try:
            async with session.get(
                f"{settings.haunted_api_url}/events",
                params={"limit": 100},
                timeout=aiohttp.ClientTimeout(total=8),
            ) as resp:
                if resp.status != 200:
                    raise HauntedAPIError(f"Events fetch failed: {resp.status}")
                events_data = await resp.json()
        except aiohttp.ClientConnectorError:
            raise HauntedAPIError("haunted-api is unreachable")

        # Fetch summary
        try:
            async with session.get(
                f"{settings.haunted_api_url}/stats/summary",
                timeout=aiohttp.ClientTimeout(total=5),
            ) as resp:
                summary = await resp.json() if resp.status == 200 else {}
        except Exception:
            summary = {}

    # Match: callsign words appear in event title or description (case-insensitive)
    callsign_words = set(callsign.lower().split())
    matched_records: list[FBIRecord] = []

    for ev in events_data:
        title_words = set((ev.get("title") or "").lower().split())
        desc_words  = set((ev.get("description") or "").lower().split())
        combined = title_words | desc_words

        if callsign_words & combined:
            matched_records.append(FBIRecord(
                event_id=ev["id"],
                title=ev["title"],
                classification=ev.get("classification", "unknown"),
                location_name=None,  # not returned by /events directly
                occurred_at=ev.get("occurred_at", ""),
                witness_count=ev.get("witness_count", 0),
                moon_phase=ev.get("moon_phase"),
                verified=ev.get("verified", False),
                kinetic=ev.get("kinetic_score", 0),
                visual=ev.get("visual_score", 0),
                thermal=ev.get("thermal_score", 0),
                electronic=ev.get("electronic_score", 0),
            ))

    return FBICheckResult(
        callsign=callsign,
        found=bool(matched_records),
        records=matched_records,
        total_events=summary.get("total_events", 0),
        total_locations=summary.get("total_locations", 0),
    )


async def get_hotspots(limit: int = 3) -> list[dict]:
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{settings.haunted_api_url}/stats/hotspots",
            params={"limit": limit},
            timeout=aiohttp.ClientTimeout(total=5),
        ) as resp:
            if resp.status != 200:
                return []
            return await resp.json()
