#!/usr/bin/env python3
"""
Multi-Vendor AI API Cost Calculator

Loads pricing from the local pricing.json store (populated by update_pricing.py)
and calculates costs for cache hit rates and input/output ratios.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from cost_engine import calculate_cost, pricing_kind, supports_cache_controls
from pricing_store import DEFAULT_PRICING_FILE, load_pricing

TOTAL_TOKENS = 1_000_000
CACHE_HIT_RATES = [0.15, 0.35, 0.55, 0.75, 0.95]
INPUT_OUTPUT_RATIOS = [10, 50, 80, 100, 200, 300]


def list_vendors(pricing_data: dict) -> list[str]:
    return sorted(pricing_data.get("vendors", {}).keys())


def list_models(pricing_data: dict, vendor: str) -> list[str]:
    return list(pricing_data["vendors"][vendor]["models"].keys())


def get_user_input(pricing_data: dict):
    print("\n" + "=" * 80)
    print("Multi-Vendor AI API Cost Calculator - Interactive Mode")
    print("=" * 80)

    vendors = list_vendors(pricing_data)
    print("\nAvailable Vendors:")
    for index, vendor in enumerate(vendors, 1):
        print(f"  {index}. {vendor}")

    vendor_input = input("\nSelect vendor number or press Enter for default [claude]: ").strip()
    if vendor_input == "":
        selected_vendor = "claude" if "claude" in vendors else vendors[0]
    else:
        try:
            selected_vendor = vendors[int(vendor_input) - 1]
        except (ValueError, IndexError):
            print("Invalid selection. Using claude.")
            selected_vendor = "claude" if "claude" in vendors else vendors[0]

    models = list_models(pricing_data, selected_vendor)
    print(f"\nAvailable Models for {selected_vendor}:")
    for index, model in enumerate(models, 1):
        print(f"  {index:2d}. {model}")

    model_input = input(f"\nSelect model (1-{len(models)}) or Enter for default [{models[0]}]: ").strip()
    selected_model = models[int(model_input) - 1] if model_input.isdigit() and 1 <= int(model_input) <= len(models) else models[0]

    cache_input = input("Cache hit rate (0-100) or Enter for default [75]: ").strip()
    cache_hit_rate = float(cache_input) / 100 if cache_input else 0.75

    ratio_input = input("Input:output ratio or Enter for default [80]: ").strip()
    input_output_ratio = int(ratio_input) if ratio_input.isdigit() else 80

    pricing = pricing_data["vendors"][selected_vendor]["models"][selected_model]
    cache_duration = "1h"
    prompt_length = "small"
    if pricing_kind(pricing) == "claude":
        duration_input = input("Cache write duration (5m or 1h) or Enter for default [1h]: ").strip().lower()
        cache_duration = duration_input if duration_input in {"5m", "1h"} else "1h"
    elif pricing_kind(pricing) == "gemini":
        length_input = input("Prompt length (small or large) or Enter for default [small]: ").strip().lower()
        prompt_length = length_input if length_input in {"small", "large"} else "small"

    return selected_vendor, selected_model, cache_hit_rate, input_output_ratio, cache_duration, prompt_length


def display_single_calculation(
    pricing: dict,
    cache_hit_rate: float,
    input_output_ratio: int,
    *,
    cache_duration: str = "1h",
    prompt_length: str = "small",
):
    calc = calculate_cost(
        pricing,
        TOTAL_TOKENS,
        input_output_ratio,
        cache_hit_rate,
        cache_duration=cache_duration,
        prompt_length=prompt_length,
    )

    print("\n" + "=" * 80)
    print("COST CALCULATION RESULT")
    print("=" * 80)
    print(f"\nTotal Tokens: {TOTAL_TOKENS:,}")
    print(f"Input:Output Ratio: {input_output_ratio}:1")
    print(f"Cache Hit Rate: {int(cache_hit_rate * 100)}%")

    if "subscription" in pricing:
        print(f"Subscription: ${pricing['subscription']}/{pricing.get('unit', 'per user/month')}")
    else:
        print(f"Output Cost: ${calc['output_cost']:.4f}")
        print(f"Cache Hit Cost: ${calc['cache_hit_cost']:.4f}")
        print(f"Cache Write Cost: ${calc['cache_write_cost']:.4f}")

    print(f"\nTOTAL COST: ${calc['total_cost']:.4f}")
    print("=" * 80)


def generate_summary_table(
    pricing: dict,
    *,
    cache_duration: str = "1h",
    prompt_length: str = "small",
) -> pd.DataFrame:
    rows = []
    for ratio in INPUT_OUTPUT_RATIOS:
        row = {"Input:Output Ratio": f"{ratio}:1"}
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(
                pricing,
                TOTAL_TOKENS,
                ratio,
                hit_rate,
                cache_duration=cache_duration,
                prompt_length=prompt_length,
            )
            row[f"{int(hit_rate * 100)}% Hit"] = f"${calc['total_cost']:.4f}"
        rows.append(row)
    return pd.DataFrame(rows)


def batch_mode(pricing_data: dict, vendor: str, model: str, cache_duration: str = "1h", prompt_length: str = "small"):
    pricing = pricing_data["vendors"][vendor]["models"][model]
    print(f"\nBatch mode: {vendor} / {model}")
    summary_df = generate_summary_table(pricing, cache_duration=cache_duration, prompt_length=prompt_length)
    print(summary_df.to_string(index=False))
    summary_df.to_csv("cost_summary.csv", index=False)
    print("\nSaved cost_summary.csv")


def generate_threshold_plot(
    pricing: dict,
    title: str,
    *,
    cache_duration: str = "1h",
    prompt_length: str = "small",
    threshold: float = 1.25,
):
    cache_hit_rates = np.linspace(0.5, 1.0, 51)
    input_output_ratios = np.linspace(0, 350, 71)
    cost_matrix = np.zeros((len(input_output_ratios), len(cache_hit_rates)))

    for row_index, ratio in enumerate(input_output_ratios):
        for col_index, hit_rate in enumerate(cache_hit_rates):
            if ratio == 0:
                cost_matrix[row_index, col_index] = calculate_cost(
                    pricing,
                    TOTAL_TOKENS,
                    1,
                    hit_rate,
                    cache_duration=cache_duration,
                    prompt_length=prompt_length,
                )["output_cost"]
            else:
                cost_matrix[row_index, col_index] = calculate_cost(
                    pricing,
                    TOTAL_TOKENS,
                    ratio,
                    hit_rate,
                    cache_duration=cache_duration,
                    prompt_length=prompt_length,
                )["total_cost"]

    fig, ax = plt.subplots(figsize=(12, 8))
    im = ax.imshow(
        cost_matrix,
        aspect="auto",
        origin="lower",
        extent=[cache_hit_rates[0], cache_hit_rates[-1], input_output_ratios[0], input_output_ratios[-1]],
        cmap=LinearSegmentedColormap.from_list("cost", ["#2ecc71", "#f1c40f", "#e74c3c"], N=100),
        vmin=0,
        vmax=max(3.0, threshold * 1.5),
    )
    ax.contour(cache_hit_rates, input_output_ratios, cost_matrix, levels=[threshold], colors="red", linewidths=3)
    plt.colorbar(im, ax=ax, label="Total Cost ($)")
    ax.set_xlabel("Cache Hit Rate")
    ax.set_ylabel("Input:Output Ratio")
    ax.set_title(f"{title}\nThreshold ${threshold:.2f}")
    filename = f"threshold_analysis_{title.replace(' ', '_')}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    print(f"Saved {filename}")
    plt.show()


def main():
    parser = argparse.ArgumentParser(description="AI API cost calculator using local pricing.json")
    parser.add_argument("--pricing-file", type=Path, default=DEFAULT_PRICING_FILE)
    parser.add_argument("--vendor", type=str)
    parser.add_argument("--model", type=str)
    parser.add_argument("--batch", action="store_true")
    parser.add_argument("--plot", action="store_true")
    parser.add_argument("--threshold", type=float, default=1.25)
    args = parser.parse_args()

    pricing_data = load_pricing(args.pricing_file)
    if not pricing_data.get("vendors"):
        print("No pricing data found. Run: python update_pricing.py")
        sys.exit(1)

    if args.batch or args.plot:
        vendor = args.vendor or "claude"
        model = args.model or list_models(pricing_data, vendor)[0]
        pricing = pricing_data["vendors"][vendor]["models"][model]
        if args.plot:
            generate_threshold_plot(pricing, f"{vendor}_{model}", threshold=args.threshold)
        else:
            batch_mode(pricing_data, vendor, model)
        return

    vendor, model, cache_hit_rate, ratio, cache_duration, prompt_length = get_user_input(pricing_data)
    pricing = pricing_data["vendors"][vendor]["models"][model]
    display_single_calculation(
        pricing,
        cache_hit_rate,
        ratio,
        cache_duration=cache_duration,
        prompt_length=prompt_length,
    )

    if supports_cache_controls(pricing):
        if input("\nRun batch table for this model? (y/n): ").strip().lower() == "y":
            batch_mode(pricing_data, vendor, model, cache_duration, prompt_length)


if __name__ == "__main__":
    main()
