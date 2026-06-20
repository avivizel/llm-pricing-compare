"""IBM watsonx.ai Granite pricing fetcher."""

from __future__ import annotations

import re
from typing import Any, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, logger

IBM_GRANITE_PRICING_URL = "https://www.ibm.com/products/watsonx-ai/pricing"


def _normalize_slug(name: str) -> str:
    slug = name.strip().lower()
    slug = re.sub(r"\s*\(deprecated\)\s*", " (deprecated)", slug, flags=re.I)
    slug = re.sub(r"\s+", "-", slug)
    slug = re.sub(r"[^a-z0-9\-().]", "", slug)
    slug = re.sub(r"-+1$", "", slug)
    return slug.strip("-")


def _display_name(raw_name: str) -> str:
    name = raw_name.strip()
    name = re.sub(r"\s*\(deprecated\)\s*", " (Deprecated)", name, flags=re.I)
    name = re.sub(r"\s+1$", "", name)

    special_cases = {
        "granite-4-h-small": "Granite 4-H Small",
        "granite-4-h-tiny": "Granite 4-H Tiny",
        "granite-4-h-micro": "Granite 4-H Micro",
        "granite-3-8b-instruct (v3.1)": "Granite 3.8B Instruct (v3.1)",
        "granite-3-2b-instruct (v3.1)": "Granite 3.2B Instruct (v3.1)",
        "granite-8b-code-instruct": "Granite 8B Code Instruct",
        "granite-3-2-8b-instruct": "Granite 3.2 8B Instruct",
        "granite-guardian-3-2b (v3.1)": "Granite Guardian 3.2B (v3.1)",
        "granite-guardian-3-8b (v3.1)": "Granite Guardian 3.8B (v3.1)",
        "granite-guardian-3-8b": "Granite Guardian 3.8B",
        "granite-timeseries-ttm-r2": "Granite Timeseries TTM R2",
        "granite-vision-3-2-2b": "Granite Vision 3.2 2B",
        "granite-vision-3-3-2b": "Granite Vision 3.3 2B",
    }
    slug_key = name.lower().replace("_", "-")
    if slug_key in special_cases:
        return special_cases[slug_key]

    return name.replace("-", " ").title()


def _parse_price_text(text: str) -> dict[str, float] | None:
    """Parse IBM pay-as-you-go price strings into input/output per MTok."""
    normalized = text.strip()
    if not normalized or normalized.lower() == "not available":
        return None

    input_match = re.search(
        r"usd\s*([\d.]+)\s*(?:per\s*1m\s*tokens?\s*)?input",
        normalized,
        re.IGNORECASE,
    )
    output_match = re.search(
        r"usd\s*([\d.]+)\s*(?:per\s*1m\s*tokens?\s*)?output",
        normalized,
        re.IGNORECASE,
    )
    data_input_match = re.search(
        r"usd\s*([\d.]+)\s*per\s*1m\s*data\s*points?\s*input",
        normalized,
        re.IGNORECASE,
    )
    data_output_match = re.search(
        r"usd\s*([\d.]+)\s*per\s*1m\s*data(?:\s*output)?\s*output",
        normalized,
        re.IGNORECASE,
    )

    if input_match and output_match:
        return {
            "base_input": float(input_match.group(1)),
            "output": float(output_match.group(1)),
        }

    if data_input_match and data_output_match:
        return {
            "base_input": float(data_input_match.group(1)),
            "output": float(data_output_match.group(1)),
        }

    single_match = re.search(r"usd\s*([\d.]+)", normalized, re.IGNORECASE)
    if single_match:
        price = float(single_match.group(1))
        return {"base_input": price, "output": price}

    return None


def _parse_ibm_granite_pricing(soup: BeautifulSoup) -> Optional[dict[str, Any]]:
    candidates: dict[str, dict[str, Any]] = {}

    for header in soup.find_all("c4d-pricing-table-header-cell"):
        raw_name = header.get_text(" ", strip=True)
        if "granite" not in raw_name.lower():
            continue

        slug = _normalize_slug(raw_name)
        price_cell = header.find_next("c4d-pricing-table-cell")
        if price_cell is None:
            continue

        price_text = price_cell.get_text(" ", strip=True)
        parsed = _parse_price_text(price_text)
        if not parsed:
            continue

        display = _display_name(raw_name)
        entry = {
            **parsed,
            "model_slug": slug,
            "note": "Fetched from IBM watsonx.ai pricing",
        }

        existing = candidates.get(display)
        if existing is None:
            candidates[display] = entry
            continue

        # Prefer later rows with separate input/output pricing.
        has_split = parsed["base_input"] != parsed["output"]
        existing_split = existing["base_input"] != existing["output"]
        if has_split and not existing_split:
            candidates[display] = entry
        elif has_split == existing_split and len(price_text) >= len(existing.get("_source_text", "")):
            candidates[display] = entry

        candidates[display]["_source_text"] = price_text

    models = {name: {k: v for k, v in data.items() if not k.startswith("_")} for name, data in candidates.items()}
    if not models:
        return None
    return {"models": models, "pricing_url": IBM_GRANITE_PRICING_URL}


def fetch_ibm_granite_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch IBM Granite model pricing from watsonx.ai."""
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", IBM_GRANITE_PRICING_URL)
    soup = fetch_pricing_page(IBM_GRANITE_PRICING_URL)
    if soup is None:
        return None

    try:
        pricing = _parse_ibm_granite_pricing(soup)
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected parsing error: %s", exc)
        return None

    if pricing:
        logger.info("Successfully parsed IBM Granite pricing (%d models)", len(pricing["models"]))
    return pricing


if __name__ == "__main__":
    import json

    result = fetch_ibm_granite_pricing(verbose=True)
    print(json.dumps(result, indent=2) if result else "Failed")
