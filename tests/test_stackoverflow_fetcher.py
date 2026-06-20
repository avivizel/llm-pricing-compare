"""Tests for fetchers/stackoverflow_survey_fetcher.py."""

import pytest
from bs4 import BeautifulSoup
from unittest.mock import Mock

from fetchers.stackoverflow_survey_fetcher import (
    STACKOVERFLOW_AI_URL,
    fetch_stackoverflow_satisfaction,
    parse_stackoverflow_survey,
)


SAMPLE_AGENTS_HTML = """
<html><body>
<h3>AI agent uses at work</h3>
<p>Have you used any of the following out-of-the-box agents, copilots or assistants?</p>
<p>ChatGPT 81.7% GitHub Copilot 67.9% Google Gemini 47.4% Claude Code 40.8%
Tabnine 5% Replit 5% Amazon Codewhisperer 3.9%</p>
</body></html>
"""


@pytest.mark.unit
def test_parse_stackoverflow_survey_extracts_usage():
    soup = BeautifulSoup(SAMPLE_AGENTS_HTML, "html.parser")
    result = parse_stackoverflow_survey(soup)

    assert result["vendor_defaults"]["github_copilot"]["usage_pct"] == 67.9
    assert result["vendor_defaults"]["gemini"]["usage_pct"] == 47.4
    assert result["vendor_defaults"]["amazon_q"]["usage_pct"] == 3.9
    assert result["vendor_defaults"]["tabnine"]["usage_pct"] == 5.0
    assert "Stack Overflow" in result["source"]


@pytest.mark.unit
def test_parse_stackoverflow_survey_empty_page():
    soup = BeautifulSoup("<html><body></body></html>", "html.parser")
    assert parse_stackoverflow_survey(soup) == {}


@pytest.mark.unit
def test_fetch_stackoverflow_success(monkeypatch):
    soup = BeautifulSoup(SAMPLE_AGENTS_HTML, "html.parser")
    monkeypatch.setattr(
        "fetchers.stackoverflow_survey_fetcher.fetch_pricing_page",
        Mock(return_value=soup),
    )
    result = fetch_stackoverflow_satisfaction(verbose=False)
    assert result is not None
    assert "github_copilot" in result["vendor_defaults"]


@pytest.mark.unit
def test_fetch_stackoverflow_network_failure(monkeypatch):
    monkeypatch.setattr(
        "fetchers.stackoverflow_survey_fetcher.fetch_pricing_page",
        Mock(return_value=None),
    )
    assert fetch_stackoverflow_satisfaction(verbose=False) is None


@pytest.mark.unit
def test_stackoverflow_url_constant():
    assert STACKOVERFLOW_AI_URL.startswith("https://")
    assert "stackoverflow.co" in STACKOVERFLOW_AI_URL
