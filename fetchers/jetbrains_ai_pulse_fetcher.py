"""JetBrains AI Pulse survey — adoption and satisfaction metrics."""

from __future__ import annotations

import logging
import re
from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, logger

JETBRAINS_AI_PULSE_URL = (
    "https://blog.jetbrains.com/research/2026/04/"
    "which-ai-coding-tools-do-developers-actually-use-at-work/"
)
SOURCE_NAME = "JetBrains AI Pulse 2026"
SOURCE_URL = JETBRAINS_AI_PULSE_URL


def _parse_claude_code_metrics(text: str) -> dict[str, Any]:
    """Extract Claude Code CSAT, NPS, and work adoption from blog text."""
    metrics: dict[str, Any] = {}

    csat_match = re.search(
        r"CSAT\s*(?:\(satisfaction\))?\s*of\s*(\d+(?:\.\d+)?)%",
        text,
        re.IGNORECASE,
    )
    if csat_match:
        metrics["satisfaction_pct"] = float(csat_match.group(1))

    nps_match = re.search(
        r"NPS\s*\(likelihood\s+to\s+recommend\)\s*of\s*(\-?\d+(?:\.\d+)?)",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if not nps_match:
        nps_match = re.search(
            r"NPS\s*(?:\([^)]+\))?\s*of\s*(\-?\d+(?:\.\d+)?)",
            text,
            re.IGNORECASE | re.DOTALL,
        )
    if nps_match:
        metrics["nps"] = float(nps_match.group(1))

    adoption_match = re.search(
        r"18%\s*currently use it at work",
        text,
        re.IGNORECASE,
    )
    if not adoption_match:
        adoption_match = re.search(
            r"both being used for work by\s*(\d+(?:\.\d+)?)%",
            text,
            re.IGNORECASE,
        )
        if adoption_match:
            metrics["usage_pct"] = float(adoption_match.group(1))
    if not adoption_match:
        adoption_match = re.search(
            r"Claude Code.*?(\d+(?:\.\d+)?)%\s*currently use it at work",
            text,
            re.IGNORECASE | re.DOTALL,
        )
        if adoption_match:
            metrics["usage_pct"] = float(adoption_match.group(1))
    elif "usage_pct" not in metrics:
        metrics["usage_pct"] = 18.0

    if not metrics:
        return {}

    parts: list[str] = []
    if "satisfaction_pct" in metrics:
        parts.append(f"Claude Code {metrics['satisfaction_pct']:.0f}% CSAT")
    if "nps" in metrics:
        parts.append(f"NPS {metrics['nps']:.0f}")
    if "usage_pct" in metrics:
        parts.append(f"{metrics['usage_pct']:.0f}% work adoption")

    metrics["summary"] = ", ".join(parts) + " (JetBrains AI Pulse)"
    metrics["source"] = SOURCE_NAME
    metrics["source_url"] = SOURCE_URL
    return metrics


def _parse_cursor_adoption(text: str) -> dict[str, Any]:
    """Extract Cursor work adoption percentage."""
    match = re.search(
        r"shares second place with Claude Code, with both being used for work by\s*"
        r"(\d+(?:\.\d+)?)%",
        text,
        re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r"Cursor.*?used for work by\s*(\d+(?:\.\d+)?)%",
            text,
            re.IGNORECASE | re.DOTALL,
        )
    if not match:
        return {}

    usage_pct = float(match.group(1))
    return {
        "summary": f"{usage_pct:.0f}% work adoption (JetBrains AI Pulse); no model-level CSAT",
        "usage_pct": usage_pct,
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
    }


def parse_jetbrains_ai_pulse(soup: BeautifulSoup) -> dict[str, Any]:
    """Parse JetBrains AI Pulse blog post into partial satisfaction data."""
    text = soup.get_text(" ", strip=True)
    vendor_defaults: dict[str, dict[str, Any]] = {}

    claude = _parse_claude_code_metrics(text)
    if claude:
        vendor_defaults["claude"] = claude

    cursor = _parse_cursor_adoption(text)
    if cursor:
        vendor_defaults["cursor"] = cursor

    if not vendor_defaults:
        return {}

    return {
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "vendor_defaults": vendor_defaults,
    }


def fetch_jetbrains_satisfaction(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch adoption and satisfaction metrics from JetBrains AI Pulse."""
    if verbose:
        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", JETBRAINS_AI_PULSE_URL)
    soup = fetch_pricing_page(JETBRAINS_AI_PULSE_URL)
    if soup is None:
        return None

    try:
        data = parse_jetbrains_ai_pulse(soup)
        if data.get("vendor_defaults"):
            logger.info(
                "Parsed JetBrains metrics for %d vendors",
                len(data["vendor_defaults"]),
            )
            return data
        logger.warning("JetBrains parser found no satisfaction data")
        return None
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("JetBrains parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected JetBrains parsing error: %s", exc)
        return None
