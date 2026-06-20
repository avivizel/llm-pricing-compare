"""Claude (Anthropic) pricing fetcher."""

from __future__ import annotations

import re
from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import (
    fetch_pricing_page,
    find_table_with_headers,
    logger,
    normalize_model_name,
    parse_price,
)

CLAUDE_CACHE_URL = "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching"
CLAUDE_PRICING_URL = CLAUDE_CACHE_URL


def _parse_claude_cache_table(soup: BeautifulSoup) -> dict[str, dict[str, float]]:
    rows = find_table_with_headers(
        soup,
        ("model", "base input", "cache writes", "cache hit", "output"),
    )
    if not rows:
        return {}

    models: dict[str, dict[str, float]] = {}
    for row in rows[1:]:
        if len(row) < 6:
            continue
        raw_name = row[0]
        if raw_name.lower() in {"model", "request"}:
            continue

        name = normalize_model_name(raw_name)
        if not name:
            continue

        models[name] = {
            "base_input": parse_price(row[1]),
            "cache_write_5m": parse_price(row[2]),
            "cache_write_1h": parse_price(row[3]),
            "cache_hit": parse_price(row[4]),
            "output": parse_price(row[5]),
        }
    return models


def _parse_claude_pricing(soup: BeautifulSoup | None) -> Optional[dict[str, Any]]:
    if soup is None:
        return None
    models = _parse_claude_cache_table(soup)
    if not models:
        return None
    return {"models": models, "pricing_url": CLAUDE_CACHE_URL}


def fetch_claude_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch Claude API pricing from Anthropic documentation."""
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", CLAUDE_CACHE_URL)
    soup = fetch_pricing_page(CLAUDE_CACHE_URL)
    if soup is None:
        return None

    try:
        pricing = _parse_claude_pricing(soup)
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected parsing error: %s", exc)
        return None

    if pricing:
        logger.info("Successfully parsed Claude pricing (%d models)", len(pricing["models"]))
    else:
        logger.warning("Failed to parse Claude pricing table")
    return pricing


if __name__ == "__main__":
    import json

    result = fetch_claude_pricing(verbose=True)
    print(json.dumps(result, indent=2) if result else "Failed")
