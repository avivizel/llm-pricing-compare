#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Satisfaction Update Script for Multi-Vendor AI Cost Calculator

Fetches latest satisfaction metrics from online surveys and leaderboards,
merging into satisfaction.json. On network failure, existing local data is preserved.

Usage:
    python update_satisfaction.py [--verbose] [--dry-run] [--regenerate-pricing]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fetchers.arena_leaderboard_fetcher import fetch_arena_satisfaction
from fetchers.jetbrains_ai_pulse_fetcher import fetch_jetbrains_satisfaction
from fetchers.stackoverflow_survey_fetcher import fetch_stackoverflow_satisfaction
from pricing_store import load_pricing, save_pricing
from satisfaction_store import (
    DEFAULT_SATISFACTION_FILE,
    load_satisfaction,
    merge_satisfaction_results,
    save_satisfaction,
)

FETCHERS = {
    "stackoverflow": fetch_stackoverflow_satisfaction,
    "jetbrains": fetch_jetbrains_satisfaction,
    "arena": fetch_arena_satisfaction,
}


def fetch_source(source_key: str, verbose: bool = False) -> tuple[bool, dict | None]:
    """Run a single satisfaction fetcher."""
    fetcher = FETCHERS.get(source_key)
    if not fetcher:
        return False, None

    if verbose:
        print(f"\n{'=' * 60}")
        print(f"Fetching {source_key.upper()} satisfaction data...")
        print(f"{'=' * 60}")

    try:
        data = fetcher(verbose=verbose)
        if data:
            if verbose:
                vendors = len(data.get("vendor_defaults", {}))
                models = sum(len(v) for v in data.get("model_overrides", {}).values())
                print(f"  Vendor defaults: {vendors}, model overrides: {models}")
            return True, data
        print(f"Failed to fetch {source_key} satisfaction; keeping local copy.")
        return False, None
    except Exception as exc:
        print(f"Error fetching {source_key} satisfaction: {exc}")
        if verbose:
            import traceback

            traceback.print_exc()
        return False, None


def regenerate_pricing_bundle(pricing_file: Path, verbose: bool = False) -> None:
    """Re-apply satisfaction to pricing.json and pricing-data.js without fetching prices."""
    data = load_pricing(pricing_file)
    save_pricing(data, pricing_file, verbose=verbose)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Update LLM satisfaction data from online surveys and leaderboards",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose output")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print merged result without writing satisfaction.json",
    )
    parser.add_argument(
        "--regenerate-pricing",
        action="store_true",
        help="After saving satisfaction, refresh pricing.json / pricing-data.js",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=str(DEFAULT_SATISFACTION_FILE.name),
        help="Output file path (default: satisfaction.json)",
    )
    parser.add_argument(
        "--source",
        choices=["all", *FETCHERS.keys()],
        default="all",
        help="Update from a specific source or all (default: all)",
    )
    args = parser.parse_args()

    output_path = Path(args.output)
    script_dir = Path(__file__).parent
    satisfaction_file = output_path if output_path.is_absolute() else script_dir / output_path
    pricing_file = script_dir / "pricing.json"

    print("LLM Satisfaction Update Script")
    print(f"Local store: {satisfaction_file}")
    print("Strategy: fetch live metrics, merge into local satisfaction.json.\n")

    current = load_satisfaction(satisfaction_file)
    sources_to_run = list(FETCHERS.keys()) if args.source == "all" else [args.source]

    source_results: dict[str, tuple[bool, dict | None]] = {}
    for source_key in sources_to_run:
        success, payload = fetch_source(source_key, args.verbose)
        source_results[source_key] = (success, payload)

    updated = merge_satisfaction_results(current, source_results)
    success_count = sum(1 for ok, _ in source_results.values() if ok)
    attempted = len(source_results)

    print(f"\n{'=' * 60}")
    print("Update Summary")
    print(f"{'=' * 60}")
    print(f"Successfully fetched: {success_count}/{attempted} sources")

    if success_count == 0:
        print("No sources succeeded; satisfaction.json unchanged.")
        sys.exit(1)

    if args.dry_run:
        print("\nDry run — merged result (not saved):")
        preview = json.dumps(updated, indent=2, ensure_ascii=False)
        try:
            print(preview[:4000])
        except UnicodeEncodeError:
            print(preview[:4000].encode("ascii", errors="replace").decode("ascii"))
        if len(preview) > 4000:
            print("... (truncated)")
        sys.exit(0)

    save_satisfaction(updated, satisfaction_file, verbose=args.verbose)
    print(f"Saved to: {satisfaction_file}")
    if updated.get("updated"):
        print(f"Last updated: {updated['updated']}")
    if updated.get("source"):
        print(f"Source: {updated['source']}")

    if args.regenerate_pricing:
        print("\nRegenerating pricing.json and pricing-data.js...")
        regenerate_pricing_bundle(pricing_file, verbose=args.verbose)

    sys.exit(0)


if __name__ == "__main__":
    main()
