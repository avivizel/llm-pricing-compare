"""Stack Overflow Developer Survey — AI agent tool usage metrics."""

from __future__ import annotations

import logging
import re
from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, logger

STACKOVERFLOW_AI_URL = "https://survey.stackoverflow.co/2025/ai"
SOURCE_NAME = "Stack Overflow Developer Survey 2025"
SOURCE_URL = "https://survey.stackoverflow.co/2025/ai"

# Survey labels → internal vendor keys (usage among AI-agent developers).
TOOL_VENDOR_MAP: dict[str, str] = {
    "GitHub Copilot": "github_copilot",
    "Google Gemini": "gemini",
    "Claude Code": "claude",
    "Amazon Codewhisperer": "amazon_q",
    "Tabnine": "tabnine",
    "Replit": "replit",
    "ChatGPT": "openai",
}

AGENTS_SECTION_MARKER = (
    "Have you used any of the following out-of-the-box agents, copilots or assistants?"
)


def _parse_tool_usage(text: str) -> dict[str, float]:
    """Extract tool-name → usage % pairs from survey page text."""
    usage: dict[str, float] = {}
    section = text
    marker_idx = text.find(AGENTS_SECTION_MARKER)
    if marker_idx >= 0:
        section = text[marker_idx : marker_idx + 2500]

    for label, vendor_key in TOOL_VENDOR_MAP.items():
        pattern = re.compile(
            re.escape(label) + r"\s*(\d+(?:\.\d+)?)%",
            re.IGNORECASE,
        )
        match = pattern.search(section)
        if match:
            usage[vendor_key] = float(match.group(1))
    return usage


def _build_vendor_entry(vendor_key: str, usage_pct: float) -> dict[str, Any]:
    summary = f"{usage_pct}% AI-agent usage (Stack Overflow survey)"
    return {
        "summary": summary,
        "usage_pct": usage_pct,
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
    }


def parse_stackoverflow_survey(soup: BeautifulSoup) -> dict[str, Any]:
    """Parse Stack Overflow AI survey page into partial satisfaction data."""
    text = soup.get_text(" ", strip=True)
    usage_by_vendor = _parse_tool_usage(text)

    vendor_defaults: dict[str, dict[str, Any]] = {}
    for vendor_key, usage_pct in usage_by_vendor.items():
        vendor_defaults[vendor_key] = _build_vendor_entry(vendor_key, usage_pct)

    if not vendor_defaults:
        return {}

    return {
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "vendor_defaults": vendor_defaults,
    }


def fetch_stackoverflow_satisfaction(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch AI agent usage metrics from the Stack Overflow Developer Survey."""
    if verbose:
        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", STACKOVERFLOW_AI_URL)
    soup = fetch_pricing_page(STACKOVERFLOW_AI_URL)
    if soup is None:
        return None

    try:
        data = parse_stackoverflow_survey(soup)
        if data.get("vendor_defaults"):
            logger.info(
                "Parsed Stack Overflow usage for %d vendors",
                len(data["vendor_defaults"]),
            )
            return data
        logger.warning("Stack Overflow parser found no tool usage data")
        return None
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Stack Overflow parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected Stack Overflow parsing error: %s", exc)
        return None
