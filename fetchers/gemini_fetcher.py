"""Google Gemini pricing fetcher."""

from __future__ import annotations

import re
from typing import Any, Optional

from bs4 import BeautifulSoup, Tag

from .base import fetch_pricing_page, logger, parse_price

GEMINI_PRICING_URL = "https://ai.google.dev/pricing"

TARGET_MODELS = {
    "Gemini 3.5 Flash": "Gemini 3.5 Flash",
    "Gemini 3.1 Flash-Lite": "Gemini 3.1 Flash-Lite",
    "Gemini 3.1 Pro Preview": "Gemini 3.1 Pro",
}


def _paid_tier_cell(row: list[str]) -> str:
    return row[2] if len(row) > 2 else ""


def _first_price(text: str) -> float:
    match = re.search(r"\$\s*([\d.]+)", text.replace(",", ""))
    return float(match.group(1)) if match else 0.0


def _tier_prices(text: str) -> tuple[float, float]:
    """Parse small/large tier prices from a paid-tier cell."""
    small = large = None
    for match in re.finditer(
        r"\$\s*([\d.]+)(?:[,\s]+prompts\s*(<=|>)\s*(\d+)k(?:\s*tokens)?)?",
        text,
        re.IGNORECASE,
    ):
        price = float(match.group(1))
        comparator = match.group(2)
        if comparator == "<=":
            small = price
        elif comparator == ">":
            large = price
        elif small is None:
            small = price

    if small is None and large is None:
        return 0.0, 0.0
    if small is None:
        small = large
    if large is None:
        large = small
    return small, large


def _table_has_free_tier(table: Tag) -> bool:
    for row in table.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]
        if len(cells) >= 2 and cells[1].lower() == "free of charge":
            return True
    return False


def _parse_model_table(table: Tag, display_name: str) -> dict[str, Any] | None:
    rows = []
    for row in table.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]
        if cells:
            rows.append(cells)

    input_small = input_large = output_small = output_large = cache_small = cache_large = None
    storage = None
    free_tier = False

    for row in rows:
        label = row[0].lower()
        paid = _paid_tier_cell(row)
        if not paid or paid.lower() in {"not available", "free of charge"}:
            if "free of charge" in " ".join(row).lower():
                free_tier = True
            continue
        if label.startswith("input price"):
            if "<= 200k" in paid or "> 200k" in paid:
                input_small, input_large = _tier_prices(paid)
            else:
                input_small = _first_price(paid)
                input_large = input_small
        elif label.startswith("output price"):
            if "<= 200k" in paid or "> 200k" in paid:
                output_small, output_large = _tier_prices(paid)
            else:
                output_small = _first_price(paid)
                output_large = output_small
        elif "context caching" in label:
            storage_match = re.search(
                r"\$\s*([\d.]+)\s*/\s*1,000,000 tokens per hour",
                paid.replace(",", ""),
            )
            if storage_match:
                storage = float(storage_match.group(1))
            cache_text = paid.split("$")[1] if "$" in paid else paid
            if "<= 200k" in paid or "> 200k" in paid:
                cache_small, cache_large = _tier_prices(paid)
            else:
                cache_small = _first_price("$" + cache_text)
                cache_large = cache_small

    if input_small is None or output_small is None:
        return None

    result: dict[str, Any] = {
        "input_small": input_small,
        "input_large": input_large or input_small,
        "output_small": output_small,
        "output_large": output_large or output_small,
        "cache_price_small": cache_small if cache_small is not None else input_small * 0.1,
        "cache_price_large": cache_large if cache_large is not None else (input_large or input_small) * 0.1,
        "free_tier": _table_has_free_tier(table),
    }
    if storage is not None:
        result["cache_storage"] = storage
    return result


def _parse_gemini_pricing(soup: BeautifulSoup | None) -> Optional[dict[str, Any]]:
    if soup is None:
        return None
    models: dict[str, dict[str, Any]] = {}

    for heading in soup.find_all(["h2", "h3"]):
        heading_text = heading.get_text(" ", strip=True)
        for prefix, display_name in TARGET_MODELS.items():
            if not heading_text.startswith(prefix):
                continue
            table = heading.find_next("table")
            if table is None:
                continue
            parsed = _parse_model_table(table, display_name)
            if parsed:
                models[display_name] = parsed

    if not models:
        return None
    return {"models": models, "pricing_url": GEMINI_PRICING_URL}


def fetch_gemini_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch Gemini API pricing."""
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", GEMINI_PRICING_URL)
    soup = fetch_pricing_page(GEMINI_PRICING_URL)
    if soup is None:
        return None

    try:
        pricing = _parse_gemini_pricing(soup)
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected parsing error: %s", exc)
        return None

    if pricing:
        logger.info("Successfully parsed Gemini pricing (%d models)", len(pricing["models"]))
    return pricing


if __name__ == "__main__":
    import json

    result = fetch_gemini_pricing(verbose=True)
    print(json.dumps(result, indent=2) if result else "Failed")
