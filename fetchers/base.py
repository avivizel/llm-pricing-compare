"""
Base Fetcher Module

Provides shared utilities for all pricing fetchers:
- HTTP request handling
- Price parsing helpers
- Generic table extraction
"""

from __future__ import annotations

import logging
import re
from typing import Any, Callable, Optional

import requests
from bs4 import BeautifulSoup, Tag

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 30
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

PRICE_PATTERN = re.compile(
    r"\$\s*([\d,]+(?:\.\d+)?)\s*(?:/\s*(?:MTok|1M tokens?|million tokens?))?",
    re.IGNORECASE,
)


def fetch_pricing_page(url: str, timeout: int = DEFAULT_TIMEOUT) -> Optional[BeautifulSoup]:
    """Fetch and parse a pricing page."""
    try:
        headers = {"User-Agent": DEFAULT_USER_AGENT}
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        logger.info("Successfully fetched %s (Status: %s)", url, response.status_code)
        return BeautifulSoup(response.text, "html.parser")
    except requests.Timeout as exc:
        logger.error("Timeout fetching %s: %s", url, exc)
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response else "unknown"
        logger.error("HTTP error %s for %s: %s", status_code, url, exc)
    except requests.RequestException as exc:
        logger.error("Request error for %s: %s", url, exc)
    except Exception as exc:
        logger.error("Unexpected error fetching %s: %s", url, exc)
    return None


def parse_price(price_text: str) -> float:
    """
    Parse a price string into a float (USD per MTok unless noted otherwise).

    Handles:
      "$2.50" -> 2.50
      "$2.50 / MTok" -> 2.50
      "$2.50 / 1M tokens" -> 2.50
    """
    if not price_text:
        return 0.0

    match = PRICE_PATTERN.search(price_text.replace(",", ""))
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return 0.0

    cleaned = re.sub(r"[^\d.]", "", price_text.replace(",", ""))
    if not cleaned:
        return 0.0
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def parse_mtok_prices(text: str) -> list[float]:
    """Extract all MTok-style prices from a text block."""
    return [parse_price(match.group(0)) for match in PRICE_PATTERN.finditer(text.replace(",", ""))]


def normalize_model_name(name: str) -> str:
    """Normalize vendor model labels for display keys."""
    cleaned = re.sub(r"\s+", " ", name.strip())
    cleaned = re.sub(r"\([^)]*\)", "", cleaned).strip()
    cleaned = cleaned.replace("Claude ", "")
    return cleaned


def extract_tables(soup: BeautifulSoup) -> list[list[list[str]]]:
    """Return all HTML tables as row/column string matrices."""
    tables: list[list[list[str]]] = []
    for table in soup.find_all("table"):
        rows: list[list[str]] = []
        for row in table.find_all("tr"):
            cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]
            if cells:
                rows.append(cells)
        if rows:
            tables.append(rows)
    return tables


def find_table_with_headers(soup: BeautifulSoup, required_headers: tuple[str, ...]) -> Optional[list[list[str]]]:
    """Find the first table whose header row contains all required header fragments."""
    required = [header.lower() for header in required_headers]
    for rows in extract_tables(soup):
        header = " ".join(rows[0]).lower()
        if all(fragment in header for fragment in required):
            return rows
    return None


def section_text_after_heading(soup: BeautifulSoup, heading_prefix: str, max_nodes: int = 40) -> str:
    """Collect text following a heading that starts with the given prefix."""
    for heading in soup.find_all(["h1", "h2", "h3", "h4"]):
        label = heading.get_text(" ", strip=True)
        if not label.startswith(heading_prefix):
            continue

        chunks = [label]
        node: Optional[Tag] = heading
        steps = 0
        while node and steps < max_nodes:
            node = node.find_next()
            if node is None:
                break
            if node.name in {"h1", "h2", "h3", "h4"} and node is not heading:
                break
            text = node.get_text(" ", strip=True)
            if text:
                chunks.append(text)
            steps += 1
        return " ".join(chunks)
    return ""


def fetch_vendor_pricing(
    vendor_name: str,
    url: str,
    parser_func: Callable[[BeautifulSoup], Optional[dict[str, Any]]],
    verbose: bool = False,
) -> Optional[dict[str, Any]]:
    """Generic pricing fetcher for any vendor."""
    if verbose:
        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", url)
    soup = fetch_pricing_page(url)
    if soup is None:
        return None

    try:
        pricing_data = parser_func(soup)
        if pricing_data and pricing_data.get("models"):
            logger.info("Successfully parsed %s pricing", vendor_name)
            return pricing_data
        logger.warning("Parser returned no models for %s", vendor_name)
        return None
    except (AttributeError, KeyError, ValueError) as exc:
        logger.error("Parsing error for %s: %s", vendor_name, exc)
        return None
    except Exception as exc:
        logger.error("Unexpected error for %s: %s", vendor_name, exc)
        return None
