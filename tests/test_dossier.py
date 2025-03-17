"""
Unit tests for dossier assembly and FBI check logic.
No network calls — everything mocked with dataclasses.
"""

import pytest
from bot.services.codename import GeneratedCallsign
from bot.services.haunted import FBICheckResult, FBIRecord
from bot.services.dossier import build_dossier, build_check_only, _score_bar, _threat_to_skulls


def make_callsign(style="military", value="IRON FALCON"):
    return GeneratedCallsign(
        value=value,
        style=style,
        language="en",
        word_count=2,
        namespace="telegram",
        codename_id=42,
    )


def make_record(**kwargs):
    defaults = dict(
        event_id=1, title="Object levitation", classification="poltergeist",
        location_name="Old Manor", occurred_at="2025-02-10T20:45:00",
        witness_count=3, moon_phase="Full Moon", verified=True,
        kinetic=0.8, visual=0.2, thermal=0.1, electronic=0.1,
    )
    defaults.update(kwargs)
    return FBIRecord(**defaults)


# ── _score_bar ──

def test_score_bar_empty():
    assert _score_bar(0.0) == "░░░░░░░░"

def test_score_bar_full():
    assert _score_bar(1.0) == "████████"

def test_score_bar_half():
    result = _score_bar(0.5)
    assert "█" in result and "░" in result
    assert len(result) == 8


# ── _threat_to_skulls ──

def test_threat_skulls_zero():
    result = _threat_to_skulls(0.0)
    assert result.count("☠️") == 1   # minimum 1

def test_threat_skulls_max():
    result = _threat_to_skulls(1.0)
    assert result.count("☠️") == 5

def test_threat_skulls_mid():
    result = _threat_to_skulls(0.5)
    assert 2 <= result.count("☠️") <= 4


# ── FBICheckResult ──

def test_fbi_result_no_match():
    result = FBICheckResult(callsign="AMBER FOX", found=False, total_events=100)
    assert result.highest_threat is None
    assert result.found is False

def test_fbi_result_with_records():
    rec1 = make_record(event_id=1, kinetic=0.8, visual=0.1, thermal=0.1, electronic=0.1)
    rec2 = make_record(event_id=2, kinetic=0.2, visual=0.9, thermal=0.5, electronic=0.4)
    result = FBICheckResult(callsign="TEST", found=True, records=[rec1, rec2])
    assert result.highest_threat.event_id == 2   # rec2 has higher avg

def test_fbi_threat_score():
    rec = make_record(kinetic=1.0, visual=1.0, thermal=1.0, electronic=1.0)
    assert rec.threat_score == 1.0

def test_fbi_threat_score_zero():
    rec = make_record(kinetic=0, visual=0, thermal=0, electronic=0)
    assert rec.threat_score == 0.0


# ── build_dossier ──

def test_dossier_clean():
    cs = make_callsign()
    fbi = FBICheckResult(callsign=cs.value, found=False, total_events=50, total_locations=5)
    text = build_dossier(cs, fbi)
    assert "IRON FALCON" in text
    assert "CLEAN" in text
    assert "50" in text

def test_dossier_found():
    cs = make_callsign()
    rec = make_record()
    fbi = FBICheckResult(callsign=cs.value, found=True, records=[rec])
    text = build_dossier(cs, fbi)
    assert "MATCH FOUND" in text
    assert "Object levitation" in text

def test_dossier_contains_clearance():
    cs = make_callsign(style="military")
    fbi = FBICheckResult(callsign=cs.value, found=False)
    text = build_dossier(cs, fbi)
    assert "ALPHA" in text

def test_dossier_cosmic_style():
    cs = make_callsign(style="cosmic", value="DARK NEBULA")
    fbi = FBICheckResult(callsign=cs.value, found=False)
    text = build_dossier(cs, fbi)
    assert "OMEGA" in text

def test_dossier_shows_max_3_records():
    cs = make_callsign()
    records = [make_record(event_id=i) for i in range(6)]
    fbi = FBICheckResult(callsign=cs.value, found=True, records=records)
    text = build_dossier(cs, fbi)
    # Only 3 records shown inline
    assert text.count("Event #") == 3
    assert "3 more" in text

def test_dossier_no_records_no_more_line():
    cs = make_callsign()
    records = [make_record(event_id=i) for i in range(2)]
    fbi = FBICheckResult(callsign=cs.value, found=True, records=records)
    text = build_dossier(cs, fbi)
    assert "more records" not in text


# ── build_check_only ──

def test_check_only_not_found():
    fbi = FBICheckResult(callsign="GHOST", found=False, total_events=200)
    text = build_check_only("GHOST", fbi)
    assert "NOT ON FILE" in text
    assert "200" in text

def test_check_only_found():
    rec = make_record(title="Strange lights over bridge")
    fbi = FBICheckResult(callsign="GHOST", found=True, records=[rec])
    text = build_check_only("GHOST", fbi)
    assert "BUREAU RECORD FOUND" in text
    assert "Strange lights" in text
