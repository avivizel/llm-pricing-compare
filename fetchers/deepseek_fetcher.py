"""DeepSeek pricing fetcher."""

from __future__ import annotations

from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, find_table_with_headers, logger, parse_price

DEEPSEEK_PRICING_URL = "https://api-docs.deepseek.com/quick_start/pricing/"


def _parse_deepseek_pricing(soup: BeautifulSoup) -> Optional[dict[str, Any]]:
    rows = find_table_with_headers(soup, ("model",))
    if not rows:
        return None

    # Transpose pricing rows: label row + two model columns
    flash: dict[str, float] = {}
    pro: dict[str, float] = {}

    for row in rows:
        label = row[0].upper()
        if len(row) < 3:
            continue
        if "CACHE HIT" in label:
            flash["cached_input"] = parse_price(row[1])
            pro["cached_input"] = parse_price(row[2])
        elif "CACHE MISS" in label or ("INPUT" in label and "CACHE" not in label):
            flash["base_input"] = parse_price(row[1])
            pro["base_input"] = parse_price(row[2])
        elif "OUTPUT" in label:
            flash["output"] = parse_price(row[1])
            pro["output"] = parse_price(row[2])

    models: dict[str, dict[str, float]] = {}
    if flash.get("base_input"):
        models["DeepSeek V4 Flash"] = flash
    if pro.get("base_input"):
        models["DeepSeek V4 Pro"] = pro

    if not models:
        return None
    return {"models": models, "pricing_url": DEEPSEEK_PRICING_URL}


def fetch_deepseek_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", DEEPSEEK_PRICING_URL)
    soup = fetch_pricing_page(DEEPSEEK_PRICING_URL)
    if soup is None:
        return None
    return _parse_deepseek_pricing(soup)
