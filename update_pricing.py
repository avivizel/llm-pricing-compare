#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pricing Update Script for Multi-Vendor AI Cost Calculator

Fetches latest pricing from vendor websites and stores it locally in pricing.json.
On network failure, existing local pricing is preserved.

Usage:
    python update_pricing.py [--verbose] [--vendor claude|all]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from fetchers.claude_fetcher import fetch_claude_pricing
from fetchers.deepseek_fetcher import fetch_deepseek_pricing
from fetchers.gemini_fetcher import fetch_gemini_pricing
from fetchers.ibm_granite_fetcher import fetch_ibm_granite_pricing
from fetchers.openai_fetcher import fetch_openai_pricing
from fetchers.subscription_fetcher import (
    fetch_amazon_q_pricing,
    fetch_cursor_pricing,
    fetch_github_copilot_pricing,
    fetch_replit_pricing,
    fetch_tabnine_pricing,
)
from pricing_store import (
    FETCHABLE_VENDORS,
    build_update_result,
    load_pricing,
    save_pricing,
)


def load_current_pricing(pricing_file: Path) -> dict | None:
    """Backward-compatible loader used by tests."""
    if not pricing_file.exists():
        return None
    return load_pricing(pricing_file)


def _fetch_vendor_pricing(vendor: str, verbose: bool = False) -> dict | None:
    """Dispatch to vendor fetchers using module-level names (test-friendly)."""
    fetchers = {
        "claude": globals()["fetch_claude_pricing"],
        "openai": globals()["fetch_openai_pricing"],
        "gemini": globals()["fetch_gemini_pricing"],
        "deepseek": globals()["fetch_deepseek_pricing"],
        "github_copilot": globals()["fetch_github_copilot_pricing"],
        "cursor": globals()["fetch_cursor_pricing"],
        "tabnine": globals()["fetch_tabnine_pricing"],
        "replit": globals()["fetch_replit_pricing"],
        "amazon_q": globals()["fetch_amazon_q_pricing"],
        "ibm_granite": globals()["fetch_ibm_granite_pricing"],
    }
    fetcher = fetchers.get(vendor)
    return fetcher(verbose=verbose) if fetcher else None


FETCHABLE_VENDOR_KEYS = [
    "claude",
    "openai",
    "gemini",
    "deepseek",
    "github_copilot",
    "cursor",
    "tabnine",
    "replit",
    "amazon_q",
    "ibm_granite",
]


def update_vendor_pricing(
    vendor: str,
    current_data: dict,
    verbose: bool = False,
) -> tuple[bool, dict]:
    """Update pricing for a specific vendor."""
    existing = current_data.get("vendors", {}).get(vendor, {})

    if vendor not in FETCHABLE_VENDOR_KEYS:
        print(f"Unknown vendor: {vendor}")
        if verbose:
            print(f"  No live fetcher for {vendor}; keeping local pricing.")
        return False, existing

    if verbose:
        print(f"\n{'=' * 60}")
        print(f"Fetching {vendor.upper()} pricing...")
        print(f"{'=' * 60}")

    try:
        pricing = _fetch_vendor_pricing(vendor, verbose=verbose)
        if pricing and pricing.get("models"):
            if verbose:
                print(f"  Models fetched: {len(pricing['models'])}")
            return True, pricing
        print(f"Failed to fetch {vendor} pricing; keeping local copy.")
        return False, existing
    except Exception as exc:
        print(f"Error fetching {vendor} pricing: {exc}")
        if verbose:
            import traceback

            traceback.print_exc()
        return False, existing


def main() -> None:
    parser = argparse.ArgumentParser(description="Update AI API pricing from vendor websites")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
    parser.add_argument(
        "--vendor",
        choices=["all", *FETCHABLE_VENDORS],
        default="all",
        help="Update a specific vendor or all fetchable vendors (default: all)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="pricing.json",
        help="Output file path (default: pricing.json)",
    )
    args = parser.parse_args()

    script_dir = Path(__file__).parent
    pricing_file = script_dir / args.output

    print("AI API Pricing Update Script")
    print(f"Local store: {pricing_file}")
    print("Strategy: fetch live prices, then save locally for offline use.\n")

    current_data = load_current_pricing(pricing_file) or {
        "last_updated": None,
        "version": "1.1",
        "source": "Automated fetch from vendor websites",
        "vendors": {},
    }

    vendors_to_update = FETCHABLE_VENDOR_KEYS if args.vendor == "all" else [args.vendor]

    vendor_results: dict[str, tuple[bool, dict]] = {}
    for vendor in vendors_to_update:
        success, payload = update_vendor_pricing(vendor, current_data, args.verbose)
        vendor_results[vendor] = (success, payload)

    updated_data = build_update_result(current_data, vendor_results)
    save_pricing(updated_data, pricing_file)

    success_count = updated_data["update_summary"]["vendors_successful"]
    attempted = updated_data["update_summary"]["vendors_attempted"]

    print(f"\n{'=' * 60}")
    print("Update Summary")
    print(f"{'=' * 60}")
    print(f"Successfully updated: {success_count}/{attempted} fetchable vendors")
    if success_count < attempted:
        print(f"Failed or skipped: {attempted - success_count} vendors (local data kept)")
    if updated_data.get("last_updated"):
        print(f"Last updated: {updated_data['last_updated']}")
    print(f"Saved to: {pricing_file}")

    sys.exit(0 if success_count > 0 else 1)


if __name__ == "__main__":
    main()
