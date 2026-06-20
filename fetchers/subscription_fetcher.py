"""Fetch subscription pricing from vendor marketing pages."""

from __future__ import annotations

import re
from typing import Any, Callable, Optional

from bs4 import BeautifulSoup

from .base import fetch_pricing_page, logger, parse_price

SubscriptionParser = Callable[[BeautifulSoup], Optional[dict[str, Any]]]


def _parse_dollar_plans(soup: BeautifulSoup, plan_names: dict[str, str]) -> dict[str, dict[str, Any]]:
    text = soup.get_text("\n", strip=True)
    models: dict[str, dict[str, Any]] = {}
    for display_name, needle in plan_names.items():
        idx = text.lower().find(needle.lower())
        if idx < 0:
            continue
        window = text[idx : idx + 400]
        prices = re.findall(r"\$\s*([\d]+(?:\.\d+)?)", window)
        if not prices:
            continue
        models[display_name] = {
            "subscription": float(prices[0]),
            "unit": "per user/month",
            "note": "Subscription-based pricing",
        }
    return models


def fetch_github_copilot_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    url = "https://github.com/features/copilot/plans"
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")
    soup = fetch_pricing_page(url)
    if soup is None:
        return None
    models = _parse_dollar_plans(
        soup,
        {
            "Copilot Individual": "Individual",
            "Copilot Business": "Business",
            "Copilot Enterprise": "Enterprise",
        },
    )
    return {"models": models, "pricing_url": url} if models else None


def fetch_cursor_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    url = "https://cursor.com/pricing"
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")
    soup = fetch_pricing_page(url)
    if soup is None:
        return None
    text = soup.get_text("\n", strip=True)
    models: dict[str, dict[str, Any]] = {}
    for name, pattern in {
        "Cursor Pro": r"Pro[^\$]{0,80}\$\s*([\d.]+)",
        "Cursor Business": r"Business[^\$]{0,80}\$\s*([\d.]+)",
    }.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            models[name] = {
                "subscription": float(match.group(1)),
                "unit": "per user/month",
                "note": "Subscription-based pricing with usage limits",
            }
    return {"models": models, "pricing_url": url} if models else None


def fetch_tabnine_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    url = "https://www.tabnine.com/pricing"
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")
    soup = fetch_pricing_page(url)
    if soup is None:
        return None
    models = _parse_dollar_plans(
        soup,
        {
            "Tabnine Pro": "Pro",
            "Tabnine Enterprise": "Enterprise",
        },
    )
    return {"models": models, "pricing_url": url} if models else None


def fetch_replit_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    url = "https://replit.com/pricing"
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")
    soup = fetch_pricing_page(url)
    if soup is None:
        return None
    models = _parse_dollar_plans(
        soup,
        {
            "Replit Core": "Core",
            "Replit Teams": "Teams",
        },
    )
    return {"models": models, "pricing_url": url} if models else None


def fetch_amazon_q_pricing(verbose: bool = False) -> Optional[dict[str, Any]]:
    url = "https://aws.amazon.com/q/developer/pricing/"
    if verbose:
        import logging

        logging.basicConfig(level=logging.INFO, format="  %(message)s")
    soup = fetch_pricing_page(url)
    if soup is None:
        return None
    text = soup.get_text("\n", strip=True)
    models: dict[str, dict[str, Any]] = {}
    pro_match = re.search(r"Q Developer Pro[^\$]{0,120}\$\s*([\d.]+)", text, re.IGNORECASE)
    if pro_match:
        models["Amazon Q Developer Pro"] = {
            "subscription": float(pro_match.group(1)),
            "unit": "per user/month",
            "note": "Subscription-based pricing",
        }
    return {"models": models, "pricing_url": url} if models else None
