"""Arena coding leaderboard — model-level quality scores (best-effort)."""

from __future__ import annotations

import logging
import re
from typing import Any, Optional

import requests

from .base import DEFAULT_TIMEOUT, DEFAULT_USER_AGENT, logger

ARENA_API_URL = (
    "https://api.wulong.dev/arena-ai-leaderboards/v1/leaderboard?name=code"
)
SOURCE_NAME = "Arena AI Coding Leaderboard"
SOURCE_URL = "https://arena.ai/leaderboard"

# Arena model slug patterns → (vendor_key, pricing.json model name).
ARENA_MODEL_MAP: list[tuple[re.Pattern[str], str, str]] = [
    (re.compile(r"qwen3\.7-max", re.I), "qwen", "Qwen3.7 Max Preview"),
    (re.compile(r"kimi-k2\.6", re.I), "kimi", "Kimi K2.6"),
    (re.compile(r"glm-5\.1|glm5\.1", re.I), "glm", "GLM 5.1"),
    (re.compile(r"granite.*8b.*code", re.I), "ibm_granite", "Granite 8B Code Instruct"),
    (re.compile(r"granite.*3\.2.*8b", re.I), "ibm_granite", "Granite 3.2 8B Instruct"),
    (re.compile(r"granite.*3\.8b", re.I), "ibm_granite", "Granite 3.8B Instruct (v3.1)"),
]


def _match_arena_model(arena_name: str) -> tuple[str, str] | None:
    for pattern, vendor_key, model_name in ARENA_MODEL_MAP:
        if pattern.search(arena_name):
            return vendor_key, model_name
    return None


def _build_model_override(
    rank: int,
    score: int,
    margin: int | None,
) -> dict[str, Any]:
    if margin is not None:
        summary = f"Arena rank #{rank}, score {score}±{margin}"
    else:
        summary = f"Arena rank #{rank}, score {score}"
    entry: dict[str, Any] = {
        "summary": summary,
        "arena_rank": rank,
        "arena_score": score,
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
    }
    if margin is not None:
        entry["arena_margin"] = margin
    return entry


def parse_arena_leaderboard(payload: dict[str, Any]) -> dict[str, Any]:
    """Parse Arena API JSON into model_overrides satisfaction data."""
    models = payload.get("models") or []
    model_overrides: dict[str, dict[str, dict[str, Any]]] = {}

    for item in models:
        arena_name = str(item.get("model") or "")
        score = item.get("score")
        rank = item.get("rank")
        if score is None or rank is None:
            continue

        matched = _match_arena_model(arena_name)
        if not matched:
            continue

        vendor_key, model_name = matched
        margin = item.get("ci")
        override = _build_model_override(int(rank), int(score), int(margin) if margin else None)
        model_overrides.setdefault(vendor_key, {})[model_name] = override

    if not model_overrides:
        return {}

    return {
        "source": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "model_overrides": model_overrides,
    }


def fetch_arena_satisfaction(verbose: bool = False) -> Optional[dict[str, Any]]:
    """Fetch model-level Arena coding scores (best-effort third-party API)."""
    if verbose:
        logging.basicConfig(level=logging.INFO, format="  %(message)s")

    logger.info("Fetching from: %s", ARENA_API_URL)
    try:
        headers = {"User-Agent": DEFAULT_USER_AGENT}
        response = requests.get(ARENA_API_URL, headers=headers, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException as exc:
        logger.error("Arena API request failed: %s", exc)
        return None
    except ValueError as exc:
        logger.error("Arena API returned invalid JSON: %s", exc)
        return None

    try:
        data = parse_arena_leaderboard(payload)
        if data.get("model_overrides"):
            total = sum(len(v) for v in data["model_overrides"].values())
            logger.info("Parsed Arena overrides for %d models", total)
            return data
        logger.warning("Arena parser matched no known pricing models")
        return None
    except (AttributeError, KeyError, ValueError, TypeError) as exc:
        logger.error("Arena parsing error: %s", exc)
        return None
    except Exception as exc:
        logger.error("Unexpected Arena parsing error: %s", exc)
        return None
