#!/usr/bin/env python3
"""Refresh pricing.json from vendor websites and verify key values."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fetchers.claude_fetcher import fetch_claude_pricing
from fetchers.gemini_fetcher import fetch_gemini_pricing
from fetchers.openai_fetcher import fetch_openai_pricing
from update_pricing import update_vendor_pricing


def test_openai_line_parser():
    data = fetch_openai_pricing()
    assert data is not None
    mini = data["models"]["GPT-5.4 mini"]
    assert mini["base_input"] == 0.75
    assert mini["cached_input"] == 0.075
    assert mini["output"] == 4.5


def test_gemini_pro_tiers():
    data = fetch_gemini_pricing()
    assert data is not None
    pro = data["models"]["Gemini 3.1 Pro"]
    assert pro["input_small"] == 2.0
    assert pro["input_large"] == 4.0
    assert pro["output_small"] == 12.0
    assert pro["output_large"] == 18.0


def test_claude_has_cache_fields():
    data = fetch_claude_pricing()
    assert data is not None
    sonnet = data["models"]["Sonnet 4.6"]
    assert sonnet["cache_write_1h"] == 6.0
    assert sonnet["cache_hit"] == 0.3


if __name__ == "__main__":
    test_openai_line_parser()
    test_gemini_pro_tiers()
    test_claude_has_cache_fields()
    print("pricing fetch smoke tests passed")
