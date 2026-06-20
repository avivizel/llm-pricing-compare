"""Tests for fetchers/jetbrains_ai_pulse_fetcher.py."""

import pytest
from bs4 import BeautifulSoup
from unittest.mock import Mock

from fetchers.jetbrains_ai_pulse_fetcher import (
    JETBRAINS_AI_PULSE_URL,
    fetch_jetbrains_satisfaction,
    parse_jetbrains_ai_pulse,
)


SAMPLE_JETBRAINS_HTML = """
<html><body>
<p>GitHub Copilot is still the most widely known and adopted AI coding tool,
with 76% of developers worldwide having heard about it and 29% using it at work.</p>
<p>Cursor's growth has slowed down. In terms of adoption at work, it now shares
second place with Claude Code, with both being used for work by 18% of developers worldwide.</p>
<p>Claude Code is continuing to rapidly grow. It also has the highest product loyalty
metrics on the market, with a CSAT (satisfaction) of 91% and an NPS (likelihood to
recommend) of 54 (on a scale from -100 to +100).</p>
</body></html>
"""


@pytest.mark.unit
def test_parse_jetbrains_claude_metrics():
    soup = BeautifulSoup(SAMPLE_JETBRAINS_HTML, "html.parser")
    result = parse_jetbrains_ai_pulse(soup)

    claude = result["vendor_defaults"]["claude"]
    assert claude["satisfaction_pct"] == 91.0
    assert claude["nps"] == 54.0
    assert claude["usage_pct"] == 18.0
    assert "JetBrains" in claude["summary"]


@pytest.mark.unit
def test_parse_jetbrains_cursor_adoption():
    soup = BeautifulSoup(SAMPLE_JETBRAINS_HTML, "html.parser")
    result = parse_jetbrains_ai_pulse(soup)

    cursor = result["vendor_defaults"]["cursor"]
    assert cursor["usage_pct"] == 18.0


@pytest.mark.unit
def test_parse_jetbrains_copilot_not_in_vendor_defaults():
    """JetBrains work-adoption for Copilot is omitted to avoid overwriting SO agent usage."""
    soup = BeautifulSoup(SAMPLE_JETBRAINS_HTML, "html.parser")
    result = parse_jetbrains_ai_pulse(soup)
    assert "github_copilot" not in result.get("vendor_defaults", {})


@pytest.mark.unit
def test_parse_jetbrains_empty_page():
    soup = BeautifulSoup("<html><body></body></html>", "html.parser")
    assert parse_jetbrains_ai_pulse(soup) == {}


@pytest.mark.unit
def test_fetch_jetbrains_success(monkeypatch):
    soup = BeautifulSoup(SAMPLE_JETBRAINS_HTML, "html.parser")
    monkeypatch.setattr(
        "fetchers.jetbrains_ai_pulse_fetcher.fetch_pricing_page",
        Mock(return_value=soup),
    )
    result = fetch_jetbrains_satisfaction(verbose=False)
    assert result is not None
    assert "claude" in result["vendor_defaults"]
    assert len(result["vendor_defaults"]) == 2


@pytest.mark.unit
def test_fetch_jetbrains_network_failure(monkeypatch):
    monkeypatch.setattr(
        "fetchers.jetbrains_ai_pulse_fetcher.fetch_pricing_page",
        Mock(return_value=None),
    )
    assert fetch_jetbrains_satisfaction(verbose=False) is None


@pytest.mark.unit
def test_jetbrains_url_constant():
    assert JETBRAINS_AI_PULSE_URL.startswith("https://")
    assert "jetbrains.com" in JETBRAINS_AI_PULSE_URL
