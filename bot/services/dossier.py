"""
Dossier assembly.
Takes a generated callsign + FBI check result and renders
a formatted Telegram message with the full briefing.
"""

from __future__ import annotations
from bot.services.codename import GeneratedCallsign
from bot.services.haunted import FBICheckResult

# ── Clearance level derived from style + FBI match ──
CLEARANCE_LEVELS = {
    ("military", False):  ("ALPHA-3",  "🟩"),
    ("military", True):   ("ALPHA-5",  "🟥"),
    ("nature",   False):  ("BRAVO-2",  "🟩"),
    ("nature",   True):   ("BRAVO-4",  "🟧"),
    ("abstract", False):  ("CIPHER-1", "🟩"),
    ("abstract", True):   ("CIPHER-5", "🟥"),
    ("cosmic",   False):  ("OMEGA-2",  "🟦"),
    ("cosmic",   True):   ("OMEGA-5",  "🟥"),
}

THREAT_EMOJIS = {
    "poltergeist": "👁️",
    "apparition":  "👻",
    "electrical":  "⚡",
    "infrasound":  "🌀",
    "intelligent": "🧠",
    "residual":    "💀",
    "unknown":     "❓",
}

MOON_EMOJIS = {
    "New Moon":        "🌑",
    "Waxing Crescent": "🌒",
    "First Quarter":   "🌓",
    "Waxing Gibbous":  "🌔",
    "Full Moon":       "🌕",
    "Waning Gibbous":  "🌖",
    "Last Quarter":    "🌗",
    "Waning Crescent": "🌘",
}


def _score_bar(score: float, width: int = 8) -> str:
    filled = round(score * width)
    return "█" * filled + "░" * (width - filled)


def _threat_to_skulls(score: float) -> str:
    n = min(5, max(1, round(score * 5)))
    return "☠️" * n + "·" * (5 - n)


def build_dossier(callsign: GeneratedCallsign, fbi: FBICheckResult) -> str:
    clearance_key = (callsign.style, fbi.found)
    clearance, clr_dot = CLEARANCE_LEVELS.get(clearance_key, ("ALPHA-1", "🟩"))

    lines = [
        f"<b>╔══ OPERATION DOSSIER ══╗</b>",
        f"",
        f"<b>CALLSIGN</b>",
        f"<code>  {callsign.value}</code>",
        f"",
        f"<b>CLEARANCE LEVEL</b>",
        f"  {clr_dot} <code>{clearance}</code>",
        f"",
        f"<b>GENERATION PARAMS</b>",
        f"  Style: <code>{callsign.style.upper()}</code>  ·  Lang: <code>{callsign.language.upper()}</code>",
        f"  Namespace: <code>{callsign.namespace}</code>  ·  ID: <code>#{callsign.codename_id}</code>",
        f"",
    ]

    # ── FBI Check ──
    if fbi.found:
        top = fbi.highest_threat
        clf_emoji = THREAT_EMOJIS.get(top.classification, "❓") if top else "❓"
        moon_emoji = MOON_EMOJIS.get(top.moon_phase, "🌙") if top else "🌙"

        lines += [
            f"<b>🔴 FBI CROSS-REFERENCE — MATCH FOUND</b>",
            f"",
            f"  This callsign appears in <b>{len(fbi.records)}</b> incident record(s).",
            f"",
        ]

        for rec in fbi.records[:3]:  # show up to 3
            clf_e = THREAT_EMOJIS.get(rec.classification, "❓")
            moon_e = MOON_EMOJIS.get(rec.moon_phase, "🌙")
            lines += [
                f"  {clf_e} <b>Event #{rec.event_id}</b>",
                f"  <i>{rec.title}</i>",
                f"  Class: <code>{rec.classification.upper()}</code>  ·  {moon_e} {rec.moon_phase or '—'}",
                f"  Witnesses: {rec.witness_count}  ·  {'✅ Verified' if rec.verified else '⏳ Pending'}",
                f"  Threat: {_threat_to_skulls(rec.threat_score)}",
                f"",
            ]

        if len(fbi.records) > 3:
            lines.append(f"  <i>… and {len(fbi.records) - 3} more records.</i>\n")

        lines += [
            f"  <b>⚠️  Proceed with extreme caution.</b>",
            f"  Bureau awareness confirmed for this designation.",
            f"",
        ]
    else:
        lines += [
            f"<b>🟢 FBI CROSS-REFERENCE — CLEAN</b>",
            f"",
            f"  No paranormal incidents on record for this callsign.",
            f"  You're off the radar. <i>For now.</i>",
            f"",
            f"  Registry scanned: <b>{fbi.total_events}</b> events across",
            f"  <b>{fbi.total_locations}</b> registered locations.",
            f"",
        ]

    lines += [
        f"<b>╚══════════════════════╝</b>",
    ]

    return "\n".join(lines)


def build_check_only(name: str, fbi: FBICheckResult) -> str:
    """Shorter version for /check command — no callsign generation context."""
    if fbi.found:
        top = fbi.highest_threat
        clf_emoji = THREAT_EMOJIS.get(top.classification, "❓") if top else "❓"
        lines = [
            f"<b>🔴 BUREAU RECORD FOUND</b>",
            f"",
            f"<code>{name.upper()}</code> — <b>{len(fbi.records)}</b> incident(s)",
            f"",
        ]
        for rec in fbi.records[:5]:
            clf_e = THREAT_EMOJIS.get(rec.classification, "❓")
            lines += [
                f"  {clf_e} #{rec.event_id} · <i>{rec.title}</i>",
                f"  <code>{rec.classification.upper()}</code>  ·  {_threat_to_skulls(rec.threat_score)}",
                f"",
            ]
    else:
        lines = [
            f"<b>🟢 NOT ON FILE</b>",
            f"",
            f"<code>{name.upper()}</code>",
            f"",
            f"No paranormal records found. Clean designation.",
            f"Scanned {fbi.total_events} events in registry.",
        ]

    return "\n".join(lines)
