#!/usr/bin/env python3
"""
Multi-Vendor AI API Cost Calculator
Calculates costs for different cache hit rates and input/output ratios
Supports Claude, OpenAI, and Gemini models with interactive input
"""

import pandas as pd
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# Multi-Vendor Pricing (per MTok)
VENDOR_PRICING = {
    'claude': {
        'name': 'Claude (Anthropic)',
        'models': {
            'Opus 4.7': {
                'base_input': 5.00,
                'cache_write_5m': 6.25,
                'cache_write_1h': 10.00,
                'cache_hit': 0.50,
                'output': 25.00,
                'free': False
            },
            'Opus 4.6': {
                'base_input': 5.00,
                'cache_write_5m': 6.25,
                'cache_write_1h': 10.00,
                'cache_hit': 0.50,
                'output': 25.00,
                'free': False
            },
            'Opus 4.5': {
                'base_input': 5.00,
                'cache_write_5m': 6.25,
                'cache_write_1h': 10.00,
                'cache_hit': 0.50,
                'output': 25.00,
                'free': False
            },
            'Sonnet 4.6': {
                'base_input': 3.00,
                'cache_write_5m': 3.75,
                'cache_write_1h': 6.00,
                'cache_hit': 0.30,
                'output': 15.00,
                'free': False
            },
            'Sonnet 4.5': {
                'base_input': 3.00,
                'cache_write_5m': 3.75,
                'cache_write_1h': 6.00,
                'cache_hit': 0.30,
                'output': 15.00,
                'free': False
            },
            'Sonnet 4': {
                'base_input': 3.00,
                'cache_write_5m': 3.75,
                'cache_write_1h': 6.00,
                'cache_hit': 0.30,
                'output': 15.00,
                'free': False
            },
            'Haiku 4.5': {
                'base_input': 1.00,
                'cache_write_5m': 1.25,
                'cache_write_1h': 2.00,
                'cache_hit': 0.10,
                'output': 5.00,
                'free': False
            },
            'Haiku 3.5': {
                'base_input': 0.80,
                'cache_write_5m': 1.00,
                'cache_write_1h': 1.60,
                'cache_hit': 0.08,
                'output': 4.00,
                'free': False
            },
            'Haiku 3': {
                'base_input': 0.25,
                'cache_write_5m': 0.30,
                'cache_write_1h': 0.50,
                'cache_hit': 0.03,
                'output': 1.25,
                'free': False
            }
        }
    },
    'openai': {
        'name': 'OpenAI (GPT)',
        'models': {
            'GPT-5.5': {
                'base_input': 5.00,
                'cached_input': 0.50,
                'output': 30.00,
                'free': False
            },
            'GPT-5.4': {
                'base_input': 2.50,
                'cached_input': 0.25,
                'output': 10.00,
                'free': False
            },
            'GPT-5.4 mini': {
                'base_input': 0.75,
                'cached_input': 0.075,
                'output': 4.50,
                'free': False
            }
        }
    },
    'gemini': {
        'name': 'Google Gemini',
        'models': {
            'Gemini 3.5 Flash': {
                'input_small': 1.50,
                'input_large': 1.50,
                'output_small': 9.00,
                'output_large': 9.00,
                'cache_small': 0.15,
                'cache_large': 0.15,
                'free': True
            },
            'Gemini 3.1 Flash-Lite': {
                'input_small': 0.25,
                'input_large': 0.25,
                'output_small': 1.50,
                'output_large': 1.50,
                'cache_small': 0.025,
                'cache_large': 0.025,
                'free': True
            },
            'Gemini 3.1 Pro': {
                'input_small': 2.00,
                'input_large': 4.00,
                'output_small': 12.00,
                'output_large': 18.00,
                'cache_small': 0.20,
                'cache_large': 0.40,
                'free': False
            }
        }
    }
}

# Total tokens for calculation
TOTAL_TOKENS = 1_000_000

# Scenarios to calculate (for batch mode)
CACHE_HIT_RATES = [0.15, 0.35, 0.55, 0.75, 0.95]
INPUT_OUTPUT_RATIOS = [10, 50, 80, 100, 200, 300]


def calculate_cost_claude(total_tokens, input_output_ratio, cache_hit_rate, pricing, cache_duration='1h'):
    """Calculate cost for Claude models with duration-based cache pricing."""
    output_tokens = total_tokens / (input_output_ratio + 1)
    input_tokens = total_tokens - output_tokens
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    
    cache_write_price = pricing[f'cache_write_{cache_duration}']
    
    output_cost = (output_tokens / 1_000_000) * pricing['output']
    cache_hit_cost = (cache_hits / 1_000_000) * pricing['cache_hit']
    cache_write_cost = (cache_writes / 1_000_000) * cache_write_price
    total_cost = output_cost + cache_hit_cost + cache_write_cost
    
    return {
        'output_tokens': int(output_tokens),
        'input_tokens': int(input_tokens),
        'cache_hits': int(cache_hits),
        'cache_writes': int(cache_writes),
        'output_cost': round(output_cost, 4),
        'cache_hit_cost': round(cache_hit_cost, 4),
        'cache_write_cost': round(cache_write_cost, 4),
        'total_cost': round(total_cost, 4),
        'output_unit_price': pricing['output'],
        'cache_hit_unit_price': pricing['cache_hit'],
        'cache_write_unit_price': cache_write_price
    }


def calculate_cost_openai(total_tokens, input_output_ratio, cache_hit_rate, pricing):
    """Calculate cost for OpenAI models with simple cached/uncached pricing."""
    output_tokens = total_tokens / (input_output_ratio + 1)
    input_tokens = total_tokens - output_tokens
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    
    output_cost = (output_tokens / 1_000_000) * pricing['output']
    cache_hit_cost = (cache_hits / 1_000_000) * pricing['cached_input']
    cache_write_cost = (cache_writes / 1_000_000) * pricing['base_input']
    total_cost = output_cost + cache_hit_cost + cache_write_cost
    
    return {
        'output_tokens': int(output_tokens),
        'input_tokens': int(input_tokens),
        'cache_hits': int(cache_hits),
        'cache_writes': int(cache_writes),
        'output_cost': round(output_cost, 4),
        'cache_hit_cost': round(cache_hit_cost, 4),
        'cache_write_cost': round(cache_write_cost, 4),
        'total_cost': round(total_cost, 4),
        'output_unit_price': pricing['output'],
        'cache_hit_unit_price': pricing['cached_input'],
        'cache_write_unit_price': pricing['base_input']
    }


def calculate_cost_gemini(total_tokens, input_output_ratio, cache_hit_rate, pricing, prompt_length='small'):
    """Calculate cost for Gemini models with tiered pricing by prompt length."""
    output_tokens = total_tokens / (input_output_ratio + 1)
    input_tokens = total_tokens - output_tokens
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    
    input_price = pricing[f'input_{prompt_length}']
    output_price = pricing[f'output_{prompt_length}']
    cache_price = pricing[f'cache_{prompt_length}']
    
    output_cost = (output_tokens / 1_000_000) * output_price
    cache_hit_cost = (cache_hits / 1_000_000) * cache_price
    cache_write_cost = (cache_writes / 1_000_000) * input_price
    total_cost = output_cost + cache_hit_cost + cache_write_cost
    
    return {
        'output_tokens': int(output_tokens),
        'input_tokens': int(input_tokens),
        'cache_hits': int(cache_hits),
        'cache_writes': int(cache_writes),
        'output_cost': round(output_cost, 4),
        'cache_hit_cost': round(cache_hit_cost, 4),
        'cache_write_cost': round(cache_write_cost, 4),
        'total_cost': round(total_cost, 4),
        'output_unit_price': output_price,
        'cache_hit_unit_price': cache_price,
        'cache_write_unit_price': input_price
    }


def get_user_input():
    """Get user input for vendor, model, cache hit rate, input/output ratio, and vendor-specific options."""
    print("\n" + "=" * 80)
    print("🤖 Multi-Vendor AI API Cost Calculator - Interactive Mode")
    print("=" * 80)
    
    # Display available vendors
    print("\n📋 Available Vendors:")
    vendors = list(VENDOR_PRICING.keys())
    for i, vendor in enumerate(vendors, 1):
        print(f"  {i}. {VENDOR_PRICING[vendor]['name']}")
    
    # Get vendor selection
    print("\n" + "-" * 80)
    vendor_input = input("Select vendor (1-3) or press Enter for default [Claude]: ").strip()
    if vendor_input == "":
        selected_vendor = "claude"
    else:
        try:
            vendor_idx = int(vendor_input) - 1
            if 0 <= vendor_idx < len(vendors):
                selected_vendor = vendors[vendor_idx]
            else:
                print("⚠️  Invalid selection. Using default: Claude")
                selected_vendor = "claude"
        except ValueError:
            print("⚠️  Invalid input. Using default: Claude")
            selected_vendor = "claude"
    
    # Display available models for selected vendor
    print(f"\n📋 Available Models for {VENDOR_PRICING[selected_vendor]['name']}:")
    models = list(VENDOR_PRICING[selected_vendor]['models'].keys())
    for i, model in enumerate(models, 1):
        free_tag = " (FREE tier available)" if VENDOR_PRICING[selected_vendor]['models'][model]['free'] else ""
        print(f"  {i:2d}. {model}{free_tag}")
    
    # Get model selection
    print("\n" + "-" * 80)
    default_model = models[0]
    model_input = input(f"Select model (1-{len(models)}) or press Enter for default [{default_model}]: ").strip()
    if model_input == "":
        selected_model = default_model
    else:
        try:
            model_idx = int(model_input) - 1
            if 0 <= model_idx < len(models):
                selected_model = models[model_idx]
            else:
                print(f"⚠️  Invalid selection. Using default: {default_model}")
                selected_model = default_model
        except ValueError:
            print(f"⚠️  Invalid input. Using default: {default_model}")
            selected_model = default_model
    
    # Get cache hit rate
    print("\n" + "-" * 80)
    cache_input = input("Enter cache hit rate (0-100) or press Enter for default [75]: ").strip()
    if cache_input == "":
        cache_hit_rate = 0.75
    else:
        try:
            cache_value = float(cache_input)
            if 0 <= cache_value <= 100:
                cache_hit_rate = cache_value / 100
            else:
                print("⚠️  Invalid range. Using default: 75%")
                cache_hit_rate = 0.75
        except ValueError:
            print("⚠️  Invalid input. Using default: 75%")
            cache_hit_rate = 0.75
    
    # Get input/output ratio
    print("\n" + "-" * 80)
    ratio_input = input("Enter input:output ratio (e.g., 80 for 80:1) or press Enter for default [80]: ").strip()
    if ratio_input == "":
        input_output_ratio = 80
    else:
        try:
            ratio_value = int(ratio_input)
            if ratio_value > 0:
                input_output_ratio = ratio_value
            else:
                print("⚠️  Invalid value. Using default: 80:1")
                input_output_ratio = 80
        except ValueError:
            print("⚠️  Invalid input. Using default: 80:1")
            input_output_ratio = 80
    
    # Get vendor-specific options
    vendor_option = None
    if selected_vendor == 'claude':
        print("\n" + "-" * 80)
        duration_input = input("Enter cache write duration (5m or 1h) or press Enter for default [1h]: ").strip().lower()
        if duration_input == "":
            vendor_option = "1h"
        elif duration_input in ["5m", "1h"]:
            vendor_option = duration_input
        else:
            print("⚠️  Invalid input. Using default: 1h")
            vendor_option = "1h"
    elif selected_vendor == 'gemini':
        print("\n" + "-" * 80)
        length_input = input("Enter prompt length (small for ≤128K or large for >128K) or press Enter for default [small]: ").strip().lower()
        if length_input == "":
            vendor_option = "small"
        elif length_input in ["small", "large"]:
            vendor_option = length_input
        else:
            print("⚠️  Invalid input. Using default: small")
            vendor_option = "small"
    
    return selected_vendor, selected_model, cache_hit_rate, input_output_ratio, vendor_option


def calculate_cost(vendor, model_name, total_tokens, input_output_ratio, cache_hit_rate, vendor_option=None):
    """Universal cost calculation function that routes to vendor-specific calculators."""
    pricing = VENDOR_PRICING[vendor]['models'][model_name]
    
    if vendor == 'claude':
        cache_duration = vendor_option or '1h'
        return calculate_cost_claude(total_tokens, input_output_ratio, cache_hit_rate, pricing, cache_duration)
    elif vendor == 'openai':
        return calculate_cost_openai(total_tokens, input_output_ratio, cache_hit_rate, pricing)
    elif vendor == 'gemini':
        prompt_length = vendor_option or 'small'
        return calculate_cost_gemini(total_tokens, input_output_ratio, cache_hit_rate, pricing, prompt_length)


def display_single_calculation(vendor, model_name, cache_hit_rate, input_output_ratio, vendor_option=None):
    """Display calculation for a single scenario."""
    pricing = VENDOR_PRICING[vendor]['models'][model_name]
    calc = calculate_cost(vendor, model_name, TOTAL_TOKENS, input_output_ratio, cache_hit_rate, vendor_option)
    
    print("\n" + "=" * 80)
    print("💰 COST CALCULATION RESULT")
    print("=" * 80)
    print(f"\n📊 Configuration:")
    print(f"   Vendor: {VENDOR_PRICING[vendor]['name']}")
    print(f"   Model: {model_name}")
    if pricing['free']:
        print(f"   ✨ FREE tier available (showing paid tier costs)")
    print(f"   Total Tokens: {TOTAL_TOKENS:,}")
    print(f"   Input:Output Ratio: {input_output_ratio}:1")
    print(f"   Cache Hit Rate: {int(cache_hit_rate * 100)}%")
    if vendor == 'claude':
        print(f"   Cache Duration: {vendor_option or '1h'}")
    elif vendor == 'gemini':
        print(f"   Prompt Length: {vendor_option or 'small'} (≤128K)" if (vendor_option or 'small') == 'small' else f"   Prompt Length: {vendor_option} (>128K)")
    
    print(f"\n💵 Pricing (per MTok):")
    print(f"   Output: ${calc['output_unit_price']:.2f}")
    print(f"   Cache Hit: ${calc['cache_hit_unit_price']:.2f}")
    print(f"   Cache Write: ${calc['cache_write_unit_price']:.2f}")
    
    print(f"\n📈 Token Distribution:")
    print(f"   Output Tokens: {calc['output_tokens']:,}")
    print(f"   Input Tokens: {calc['input_tokens']:,}")
    print(f"     - Cache Hits: {calc['cache_hits']:,}")
    print(f"     - Cache Writes: {calc['cache_writes']:,}")
    
    print(f"\n💸 Cost Breakdown:")
    print(f"   Output Cost: ${calc['output_cost']:.4f}")
    print(f"   Cache Hit Cost: ${calc['cache_hit_cost']:.4f}")
    print(f"   Cache Write Cost: ${calc['cache_write_cost']:.4f}")
    print(f"\n   {'─' * 40}")
    print(f"   ✨ TOTAL COST: ${calc['total_cost']:.4f}")
    print("=" * 80)


def generate_cost_table(vendor, model_name, vendor_option=None):
    """Generate a comprehensive cost table for all scenarios."""
    results = []
    
    for ratio in INPUT_OUTPUT_RATIOS:
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(vendor, model_name, TOTAL_TOKENS, ratio, hit_rate, vendor_option)
            results.append({
                'Input:Output Ratio': f'{ratio}:1',
                'Cache Hit Rate': f'{int(hit_rate * 100)}%',
                'Output Tokens': f'{calc["output_tokens"]:,}',
                'Input Tokens': f'{calc["input_tokens"]:,}',
                'Cache Hits': f'{calc["cache_hits"]:,}',
                'Cache Writes': f'{calc["cache_writes"]:,}',
                'Output Cost': f'${calc["output_cost"]:.4f}',
                'Cache Hit Cost': f'${calc["cache_hit_cost"]:.4f}',
                'Cache Write Cost': f'${calc["cache_write_cost"]:.4f}',
                'Total Cost': f'${calc["total_cost"]:.4f}'
            })
    
    return pd.DataFrame(results)


def generate_summary_table(vendor, model_name, vendor_option=None):
    """Generate a summary table showing only total costs."""
    results = []
    
    for ratio in INPUT_OUTPUT_RATIOS:
        row = {'Input:Output Ratio': f'{ratio}:1'}
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(vendor, model_name, TOTAL_TOKENS, ratio, hit_rate, vendor_option)
            row[f'{int(hit_rate * 100)}% Hit'] = f'${calc["total_cost"]:.4f}'
        results.append(row)
    
    return pd.DataFrame(results)


def batch_mode(vendor="claude", model_name=None, vendor_option=None):
    """Run batch mode with all scenarios."""
    if model_name is None:
        model_name = list(VENDOR_PRICING[vendor]['models'].keys())[0]
    
    pricing = VENDOR_PRICING[vendor]['models'][model_name]
    
    print("=" * 80)
    print(f"{VENDOR_PRICING[vendor]['name']} {model_name} Cost Calculator - Batch Mode")
    print("=" * 80)
    print(f"\nTotal Tokens: {TOTAL_TOKENS:,}")
    if pricing['free']:
        print(f"✨ FREE tier available (showing paid tier costs)")
    print(f"\nPricing (per MTok):")
    
    if vendor == 'claude':
        print(f"  - Output: ${pricing['output']:.2f}")
        print(f"  - Cache Hit: ${pricing['cache_hit']:.2f}")
        print(f"  - Cache Write (5m): ${pricing['cache_write_5m']:.2f}")
        print(f"  - Cache Write (1h): ${pricing['cache_write_1h']:.2f}")
        print(f"  → Using: {vendor_option or '1h'}")
    elif vendor == 'openai':
        print(f"  - Output: ${pricing['output']:.2f}")
        print(f"  - Cached Input: ${pricing['cached_input']:.2f}")
        print(f"  - Base Input: ${pricing['base_input']:.2f}")
    elif vendor == 'gemini':
        prompt_len = vendor_option or 'small'
        print(f"  - Output ({prompt_len}): ${pricing[f'output_{prompt_len}']:.2f}")
        print(f"  - Cache ({prompt_len}): ${pricing[f'cache_{prompt_len}']:.2f}")
        print(f"  - Input ({prompt_len}): ${pricing[f'input_{prompt_len}']:.2f}")
        print(f"  → Using: {prompt_len} prompt length")
    
    print("\n" + "=" * 80)
    
    # Generate and display summary table
    print("\n📊 SUMMARY TABLE - Total Cost by Scenario")
    print("=" * 80)
    summary_df = generate_summary_table(vendor, model_name, vendor_option)
    print(summary_df.to_string(index=False))
    
    # Generate and display detailed table
    print("\n\n📋 DETAILED BREAKDOWN")
    print("=" * 80)
    detailed_df = generate_cost_table(vendor, model_name, vendor_option)
    print(detailed_df.to_string(index=False))
    
    # Save to CSV files
    summary_df.to_csv('cost_summary.csv', index=False)
    detailed_df.to_csv('cost_detailed.csv', index=False)
    
    print("\n" + "=" * 80)
    print("✅ Results saved to:")
    print("   - cost_summary.csv (summary table)")
    print("   - cost_detailed.csv (detailed breakdown)")
    print("=" * 80)
    
    # Additional analysis
    print("\n\n📈 KEY INSIGHTS")
    print("=" * 80)
    
    # Find cheapest and most expensive scenarios
    costs = []
    for ratio in INPUT_OUTPUT_RATIOS:
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(vendor, model_name, TOTAL_TOKENS, ratio, hit_rate, vendor_option)
            costs.append((ratio, hit_rate, calc['total_cost']))
    
    costs.sort(key=lambda x: x[2])
    cheapest = costs[0]
    most_expensive = costs[-1]
    
    print(f"\n💰 Cheapest Scenario:")
    print(f"   Ratio: {cheapest[0]}:1, Hit Rate: {int(cheapest[1]*100)}%")
    print(f"   Cost: ${cheapest[2]:.4f}")
    
    print(f"\n💸 Most Expensive Scenario:")
    print(f"   Ratio: {most_expensive[0]}:1, Hit Rate: {int(most_expensive[1]*100)}%")
    print(f"   Cost: ${most_expensive[2]:.4f}")
    
    print(f"\n📊 Cost Range: ${cheapest[2]:.4f} - ${most_expensive[2]:.4f}")
    print(f"   Difference: ${most_expensive[2] - cheapest[2]:.4f} ({((most_expensive[2]/cheapest[2] - 1) * 100):.1f}% more expensive)")
    print("=" * 80)


def generate_threshold_plot(vendor="claude", model_name=None, vendor_option=None, threshold=1.25):
    """
    Generate a threshold analysis plot showing cost as a heatmap.
    
    Args:
        vendor: Vendor name ('claude', 'openai', 'gemini')
        model_name: Name of the model
        vendor_option: Vendor-specific option (cache duration for Claude, prompt length for Gemini)
        threshold: Cost threshold to highlight (default $1.25)
    """
    if model_name is None:
        model_name = list(VENDOR_PRICING[vendor]['models'].keys())[0]
    
    # Define ranges
    cache_hit_rates = np.linspace(0.5, 1.0, 51)  # 0.5 to 1.0 with 51 points
    input_output_ratios = np.linspace(0, 350, 71)  # 0 to 350 with 71 points
    
    # Create cost matrix
    cost_matrix = np.zeros((len(input_output_ratios), len(cache_hit_rates)))
    
    for i, ratio in enumerate(input_output_ratios):
        for j, hit_rate in enumerate(cache_hit_rates):
            if ratio == 0:
                # Special case: all output tokens
                pricing = VENDOR_PRICING[vendor]['models'][model_name]
                output_tokens = TOTAL_TOKENS
                if vendor == 'claude':
                    output_cost = (output_tokens / 1_000_000) * pricing['output']
                elif vendor == 'openai':
                    output_cost = (output_tokens / 1_000_000) * pricing['output']
                elif vendor == 'gemini':
                    prompt_len = vendor_option or 'small'
                    output_cost = (output_tokens / 1_000_000) * pricing[f'output_{prompt_len}']
                total_cost = output_cost
            else:
                calc = calculate_cost(vendor, model_name, TOTAL_TOKENS, ratio, hit_rate, vendor_option)
                total_cost = calc['total_cost']
            
            cost_matrix[i, j] = total_cost
    
    # Create the plot
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Create custom colormap (green to yellow to red)
    colors = ['#2ecc71', '#f1c40f', '#e74c3c']
    n_bins = 100
    cmap = LinearSegmentedColormap.from_list('cost', colors, N=n_bins)
    
    # Plot heatmap
    im = ax.imshow(cost_matrix, aspect='auto', origin='lower',
                   extent=[cache_hit_rates[0], cache_hit_rates[-1],
                          input_output_ratios[0], input_output_ratios[-1]],
                   cmap=cmap, vmin=0, vmax=max(3.0, threshold * 1.5))
    
    # Add contour line for threshold
    contour = ax.contour(cache_hit_rates, input_output_ratios, cost_matrix,
                        levels=[threshold], colors='red', linewidths=3)
    ax.clabel(contour, inline=True, fontsize=12, fmt=f'${threshold:.2f}')
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax, label='Total Cost ($)')
    cbar.ax.axhline(y=threshold, color='red', linewidth=2, linestyle='--')
    
    # Labels and title
    ax.set_xlabel('Cache Hit Rate', fontsize=12, fontweight='bold')
    ax.set_ylabel('Input:Output Ratio', fontsize=12, fontweight='bold')
    
    title_parts = [f'Cost Threshold Analysis - {VENDOR_PRICING[vendor]["name"]} {model_name}']
    if vendor == 'claude':
        title_parts.append(f'Cache Duration: {vendor_option or "1h"}')
    elif vendor == 'gemini':
        title_parts.append(f'Prompt Length: {vendor_option or "small"}')
    title_parts.append(f'Threshold: ${threshold:.2f} | Total Tokens: {TOTAL_TOKENS:,}')
    
    ax.set_title('\n'.join(title_parts), fontsize=14, fontweight='bold', pad=20)
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
    
    # Format axes
    ax.set_xticks(np.arange(0.5, 1.05, 0.1))
    ax.set_xticklabels([f'{x:.0%}' for x in np.arange(0.5, 1.05, 0.1)])
    
    # Add text annotation
    textstr = f'Green: Below threshold\nYellow: Near threshold\nRed: Above threshold'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', bbox=props)
    
    plt.tight_layout()
    
    # Save the plot
    vendor_opt_str = f"_{vendor_option}" if vendor_option else ""
    filename = f'threshold_analysis_{vendor}_{model_name.replace(" ", "_")}{vendor_opt_str}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n📊 Threshold analysis plot saved to: {filename}")
    
    # Show the plot
    plt.show()
    
    return filename


def main():
    """Main function to run the calculator."""
    # Check if running in plot mode
    if len(sys.argv) > 1 and sys.argv[1] == '--plot':
        vendor = sys.argv[2] if len(sys.argv) > 2 else "claude"
        model = sys.argv[3] if len(sys.argv) > 3 else None
        vendor_option = sys.argv[4] if len(sys.argv) > 4 else None
        threshold = float(sys.argv[5]) if len(sys.argv) > 5 else 1.25
        
        if vendor not in VENDOR_PRICING:
            print(f"⚠️  Unknown vendor: {vendor}. Using claude")
            vendor = "claude"
        
        if model and model not in VENDOR_PRICING[vendor]['models']:
            print(f"⚠️  Unknown model: {model}. Using default")
            model = None
        
        generate_threshold_plot(vendor, model, vendor_option, threshold)
    
    # Check if running in batch mode
    elif len(sys.argv) > 1 and sys.argv[1] == '--batch':
        vendor = sys.argv[2] if len(sys.argv) > 2 else "claude"
        model = sys.argv[3] if len(sys.argv) > 3 else None
        vendor_option = sys.argv[4] if len(sys.argv) > 4 else None
        
        if vendor not in VENDOR_PRICING:
            print(f"⚠️  Unknown vendor: {vendor}. Using claude")
            vendor = "claude"
        
        if model and model not in VENDOR_PRICING[vendor]['models']:
            print(f"⚠️  Unknown model: {model}. Using default")
            model = None
        
        batch_mode(vendor, model, vendor_option)
    
    else:
        # Interactive mode
        vendor, model_name, cache_hit_rate, input_output_ratio, vendor_option = get_user_input()
        display_single_calculation(vendor, model_name, cache_hit_rate, input_output_ratio, vendor_option)
        
        # Ask if user wants to run batch mode or generate plot
        print("\n" + "-" * 80)
        batch_input = input("\nWould you like to see all scenarios for this model? (y/n): ").strip().lower()
        if batch_input == 'y':
            print("\n")
            batch_mode(vendor, model_name, vendor_option)
        
        print("\n" + "-" * 80)
        plot_input = input("\nWould you like to generate a threshold analysis plot? (y/n): ").strip().lower()
        if plot_input == 'y':
            threshold_input = input("Enter cost threshold (default $1.25): ").strip()
            threshold = float(threshold_input) if threshold_input else 1.25
            print("\n")
            generate_threshold_plot(vendor, model_name, vendor_option, threshold)


if __name__ == "__main__":
    main()

# Made with Bob
