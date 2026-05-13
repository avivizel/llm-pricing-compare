#!/usr/bin/env python3
"""
Claude API Cost Calculator
Calculates costs for different cache hit rates and input/output ratios
Supports all Claude models with interactive input
"""

import pandas as pd
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# All Claude Model Pricing (per MTok)
MODEL_PRICING = {
    'Opus 4.7': {
        'base_input': 5.00,
        'cache_write_5m': 6.25,
        'cache_write_1h': 10.00,
        'cache_hit': 0.50,
        'output': 25.00
    },
    'Opus 4.6': {
        'base_input': 5.00,
        'cache_write_5m': 6.25,
        'cache_write_1h': 10.00,
        'cache_hit': 0.50,
        'output': 25.00
    },
    'Opus 4.5': {
        'base_input': 5.00,
        'cache_write_5m': 6.25,
        'cache_write_1h': 10.00,
        'cache_hit': 0.50,
        'output': 25.00
    },
    'Opus 4.1': {
        'base_input': 15.00,
        'cache_write_5m': 18.75,
        'cache_write_1h': 30.00,
        'cache_hit': 1.50,
        'output': 75.00
    },
    'Opus 4': {
        'base_input': 15.00,
        'cache_write_5m': 18.75,
        'cache_write_1h': 30.00,
        'cache_hit': 1.50,
        'output': 75.00
    },
    'Sonnet 4.6': {
        'base_input': 3.00,
        'cache_write_5m': 3.75,
        'cache_write_1h': 6.00,
        'cache_hit': 0.30,
        'output': 15.00
    },
    'Sonnet 4.5': {
        'base_input': 3.00,
        'cache_write_5m': 3.75,
        'cache_write_1h': 6.00,
        'cache_hit': 0.30,
        'output': 15.00
    },
    'Sonnet 4': {
        'base_input': 3.00,
        'cache_write_5m': 3.75,
        'cache_write_1h': 6.00,
        'cache_hit': 0.30,
        'output': 15.00
    },
    'Sonnet 3.7 (deprecated)': {
        'base_input': 3.00,
        'cache_write_5m': 3.75,
        'cache_write_1h': 6.00,
        'cache_hit': 0.30,
        'output': 15.00
    },
    'Haiku 4.5': {
        'base_input': 1.00,
        'cache_write_5m': 1.25,
        'cache_write_1h': 2.00,
        'cache_hit': 0.10,
        'output': 5.00
    },
    'Haiku 3.5': {
        'base_input': 0.80,
        'cache_write_5m': 1.00,
        'cache_write_1h': 1.60,
        'cache_hit': 0.08,
        'output': 4.00
    },
    'Opus 3 (deprecated)': {
        'base_input': 15.00,
        'cache_write_5m': 18.75,
        'cache_write_1h': 30.00,
        'cache_hit': 1.50,
        'output': 75.00
    },
    'Haiku 3': {
        'base_input': 0.25,
        'cache_write_5m': 0.30,
        'cache_write_1h': 0.50,
        'cache_hit': 0.03,
        'output': 1.25
    }
}

# Total tokens for calculation
TOTAL_TOKENS = 1_000_000

# Scenarios to calculate (for batch mode)
CACHE_HIT_RATES = [0.15, 0.35, 0.55, 0.75, 0.95]
INPUT_OUTPUT_RATIOS = [10, 50, 80, 100, 200, 300]


def calculate_cost(total_tokens, input_output_ratio, cache_hit_rate, pricing, cache_duration='1h'):
    """
    Calculate the cost for a given scenario.
    
    Args:
        total_tokens: Total number of tokens (input + output)
        input_output_ratio: Ratio of input to output tokens (e.g., 100 means 100:1)
        cache_hit_rate: Percentage of input tokens that are cache hits (0.0 to 1.0)
        pricing: Dictionary with pricing information for the model
        cache_duration: Cache write duration ('5m' or '1h', default '1h')
    
    Returns:
        Dictionary with breakdown of costs
    """
    # Calculate output and input tokens based on ratio
    # If ratio is 100:1, then output is 1/(100+1) of total
    output_tokens = total_tokens / (input_output_ratio + 1)
    input_tokens = total_tokens - output_tokens
    
    # Calculate cache hits and misses/writes
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    
    # Select cache write price based on duration
    cache_write_price_key = f'cache_write_{cache_duration}'
    cache_write_price = pricing[cache_write_price_key]
    
    # Calculate costs (convert tokens to millions for MTok pricing)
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
        'cache_duration': cache_duration,
        'cache_write_price': cache_write_price
    }


def get_user_input():
    """Get user input for model, cache hit rate, input/output ratio, and cache duration."""
    print("\n" + "=" * 80)
    print("🤖 Claude API Cost Calculator - Interactive Mode")
    print("=" * 80)
    
    # Display available models
    print("\n📋 Available Models:")
    models = list(MODEL_PRICING.keys())
    for i, model in enumerate(models, 1):
        print(f"  {i:2d}. {model}")
    
    # Get model selection
    print("\n" + "-" * 80)
    model_input = input("Select model (1-12) or press Enter for default [Sonnet 4]: ").strip()
    if model_input == "":
        selected_model = "Sonnet 4"
    else:
        try:
            model_idx = int(model_input) - 1
            if 0 <= model_idx < len(models):
                selected_model = models[model_idx]
            else:
                print("⚠️  Invalid selection. Using default: Sonnet 4")
                selected_model = "Sonnet 4"
        except ValueError:
            print("⚠️  Invalid input. Using default: Sonnet 4")
            selected_model = "Sonnet 4"
    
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
    
    # Get cache duration
    print("\n" + "-" * 80)
    duration_input = input("Enter cache write duration (5m or 1h) or press Enter for default [1h]: ").strip().lower()
    if duration_input == "":
        cache_duration = "1h"
    elif duration_input in ["5m", "1h"]:
        cache_duration = duration_input
    else:
        print("⚠️  Invalid input. Using default: 1h")
        cache_duration = "1h"
    
    return selected_model, cache_hit_rate, input_output_ratio, cache_duration


def display_single_calculation(model_name, cache_hit_rate, input_output_ratio, cache_duration='1h'):
    """Display calculation for a single scenario."""
    pricing = MODEL_PRICING[model_name]
    calc = calculate_cost(TOTAL_TOKENS, input_output_ratio, cache_hit_rate, pricing, cache_duration)
    
    print("\n" + "=" * 80)
    print("💰 COST CALCULATION RESULT")
    print("=" * 80)
    print(f"\n📊 Configuration:")
    print(f"   Model: {model_name}")
    print(f"   Total Tokens: {TOTAL_TOKENS:,}")
    print(f"   Input:Output Ratio: {input_output_ratio}:1")
    print(f"   Cache Hit Rate: {int(cache_hit_rate * 100)}%")
    print(f"   Cache Duration: {cache_duration}")
    
    print(f"\n💵 Pricing (per MTok):")
    print(f"   Output: ${pricing['output']:.2f}")
    print(f"   Cache Hit: ${pricing['cache_hit']:.2f}")
    print(f"   Cache Write (5m): ${pricing['cache_write_5m']:.2f}")
    print(f"   Cache Write (1h): ${pricing['cache_write_1h']:.2f}")
    print(f"   → Using: ${calc['cache_write_price']:.2f} ({cache_duration})")
    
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


def generate_cost_table(model_name, cache_duration='1h'):
    """Generate a comprehensive cost table for all scenarios."""
    pricing = MODEL_PRICING[model_name]
    results = []
    
    for ratio in INPUT_OUTPUT_RATIOS:
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(TOTAL_TOKENS, ratio, hit_rate, pricing, cache_duration)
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


def generate_summary_table(model_name, cache_duration='1h'):
    """Generate a summary table showing only total costs."""
    pricing = MODEL_PRICING[model_name]
    results = []
    
    for ratio in INPUT_OUTPUT_RATIOS:
        row = {'Input:Output Ratio': f'{ratio}:1'}
        for hit_rate in CACHE_HIT_RATES:
            calc = calculate_cost(TOTAL_TOKENS, ratio, hit_rate, pricing, cache_duration)
            row[f'{int(hit_rate * 100)}% Hit'] = f'${calc["total_cost"]:.4f}'
        results.append(row)
    
    return pd.DataFrame(results)


def batch_mode(model_name="Sonnet 4", cache_duration='1h'):
    """Run batch mode with all scenarios."""
    pricing = MODEL_PRICING[model_name]
    
    print("=" * 80)
    print(f"Claude {model_name} Cost Calculator - Batch Mode")
    print("=" * 80)
    print(f"\nTotal Tokens: {TOTAL_TOKENS:,}")
    print(f"\nPricing (per MTok):")
    print(f"  - Output: ${pricing['output']:.2f}")
    print(f"  - Cache Hit: ${pricing['cache_hit']:.2f}")
    print(f"  - Cache Write (5m): ${pricing['cache_write_5m']:.2f}")
    print(f"  - Cache Write (1h): ${pricing['cache_write_1h']:.2f}")
    print(f"  → Using: {cache_duration}")
    print("\n" + "=" * 80)
    
    # Generate and display summary table
    print("\n📊 SUMMARY TABLE - Total Cost by Scenario")
    print("=" * 80)
    summary_df = generate_summary_table(model_name, cache_duration)
    print(summary_df.to_string(index=False))
    
    # Generate and display detailed table
    print("\n\n📋 DETAILED BREAKDOWN")
    print("=" * 80)
    detailed_df = generate_cost_table(model_name, cache_duration)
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
            calc = calculate_cost(TOTAL_TOKENS, ratio, hit_rate, pricing, cache_duration)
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


def generate_threshold_plot(model_name="Sonnet 4", cache_duration='1h', threshold=1.25):
    """
    Generate a threshold analysis plot showing cost as a heatmap.
    
    Args:
        model_name: Name of the Claude model
        cache_duration: Cache write duration ('5m' or '1h')
        threshold: Cost threshold to highlight (default $1.25)
    """
    pricing = MODEL_PRICING[model_name]
    
    # Define ranges
    cache_hit_rates = np.linspace(0.5, 1.0, 51)  # 0.5 to 1.0 with 51 points
    input_output_ratios = np.linspace(0, 350, 71)  # 0 to 350 with 71 points
    
    # Create cost matrix
    cost_matrix = np.zeros((len(input_output_ratios), len(cache_hit_rates)))
    
    for i, ratio in enumerate(input_output_ratios):
        for j, hit_rate in enumerate(cache_hit_rates):
            if ratio == 0:
                # Special case: all output tokens
                output_tokens = TOTAL_TOKENS
                input_tokens = 0
                cache_hits = 0
                cache_writes = 0
                output_cost = (output_tokens / 1_000_000) * pricing['output']
                total_cost = output_cost
            else:
                calc = calculate_cost(TOTAL_TOKENS, ratio, hit_rate, pricing, cache_duration)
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
    ax.set_title(f'Cost Threshold Analysis - {model_name}\n'
                f'Cache Duration: {cache_duration} | Threshold: ${threshold:.2f} | Total Tokens: {TOTAL_TOKENS:,}',
                fontsize=14, fontweight='bold', pad=20)
    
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
    filename = f'threshold_analysis_{model_name.replace(" ", "_")}_{cache_duration}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n📊 Threshold analysis plot saved to: {filename}")
    
    # Show the plot
    plt.show()
    
    return filename


def main():
    """Main function to run the calculator."""
    # Check if running in plot mode
    if len(sys.argv) > 1 and sys.argv[1] == '--plot':
        model = sys.argv[2] if len(sys.argv) > 2 else "Sonnet 4"
        cache_duration = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] in ['5m', '1h'] else '1h'
        threshold = float(sys.argv[4]) if len(sys.argv) > 4 else 1.25
        if model not in MODEL_PRICING:
            print(f"⚠️  Unknown model: {model}. Using Sonnet 4")
            model = "Sonnet 4"
        generate_threshold_plot(model, cache_duration, threshold)
    # Check if running in batch mode
    elif len(sys.argv) > 1 and sys.argv[1] == '--batch':
        model = sys.argv[2] if len(sys.argv) > 2 else "Sonnet 4"
        cache_duration = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] in ['5m', '1h'] else '1h'
        if model not in MODEL_PRICING:
            print(f"⚠️  Unknown model: {model}. Using Sonnet 4")
            model = "Sonnet 4"
        batch_mode(model, cache_duration)
    else:
        # Interactive mode
        model_name, cache_hit_rate, input_output_ratio, cache_duration = get_user_input()
        display_single_calculation(model_name, cache_hit_rate, input_output_ratio, cache_duration)
        
        # Ask if user wants to run batch mode or generate plot
        print("\n" + "-" * 80)
        batch_input = input("\nWould you like to see all scenarios for this model? (y/n): ").strip().lower()
        if batch_input == 'y':
            print("\n")
            batch_mode(model_name, cache_duration)
        
        print("\n" + "-" * 80)
        plot_input = input("\nWould you like to generate a threshold analysis plot? (y/n): ").strip().lower()
        if plot_input == 'y':
            threshold_input = input("Enter cost threshold (default $1.25): ").strip()
            threshold = float(threshold_input) if threshold_input else 1.25
            print("\n")
            generate_threshold_plot(model_name, cache_duration, threshold)


if __name__ == "__main__":
    main()

# Made with Bob
