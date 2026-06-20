"""OpenAI pricing fetcher."""

from __future__ import annotations

import re
from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, logger

OPENAI_PRICING_URL = "https://openai.com/api/pricing/"

TARGET_MODELS = (
    "GPT-5.5",
    "GPT-5.4",
    "GPT-5.4 mini",
)


def _parse_openai_pricing(soup: BeautifulSoup | None) -> Optional[dict[str, Any]]:
    if soup is None:
        return None
    lines = [line.strip() for line in soup.get_text("\n", strip=True).split("\n") if line.strip()]
    price_line = re.compile(r"^\$[\d.]+ / 1M tokens$")
    models: dict[str, dict[str, float]] = {}

    index = 0
    while index < len(lines):
        line = lines[index]
        if line not in TARGET_MODELS:
            index += 1
            continue

        prices: list[float] = []
        scan = index + 1
        while scan < len(lines) and len(prices) < 3:
            candidate = lines[scan]
            if candidate in TARGET_MODELS:
                break
            if price_line.match(candidate):
                prices.append(float(candidate.split()[0].replace("$", "")))
            scan += 1

        if len(prices) >= 3:
            models[line] = {
                "base_input": prices[0],
                "cached_input": prices[1],
                "output": prices[2],
            }
        index = scan

    if not models:
        return None
    return {"models": models, "pricing_url": OPENAI_PRICING_URL}


def fetch_openai_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch OpenAI API pricing."""
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", OPENAI_PRICING_URL)
    soup = fetch_pricing_page(OPENAI_PRICING_URL)
    if soup is None:
        return None

    try:
        pricing = _parse_openai_pricing(soup)
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected parsing error: %s", exc)
        return None

    if pricing:
        logger.info("Successfully parsed OpenAI pricing (%d models)", len(pricing["models"]))
    return pricing


if __name__ == "__main__":
    import json

    result = fetch_openai_pricing(verbose=True)
    print(json.dumps(result, indent=2) if result else "Failed")
