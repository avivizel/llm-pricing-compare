# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Project Overview
AI API cost calculator with dual interfaces:
- **Multi-vendor web calculator** (`index-multi-vendor.html`): Claude, OpenAI, Gemini - standalone HTML
- **Claude-only web calculator** (`index.html`): Original version - standalone HTML
- **Python CLI** (`cost_calculator.py`): Claude only with batch/plot modes

## Running the Tools

**Multi-vendor web calculator (NEW):**
```bash
open index-multi-vendor.html  # macOS
```

**Claude-only web calculator (original):**
```bash
open index.html  # macOS
```

**Python CLI (Claude only):**
```bash
# Interactive mode
python3 cost_calculator.py

# Batch mode - generates CSV files
python3 cost_calculator.py --batch "Sonnet 4" 1h

# Plot mode - generates PNG heatmap
python3 cost_calculator.py --plot "Sonnet 4" 1h 1.25
```

## Non-Obvious Implementation Details

1. **Token calculation uses ratio formula**: For input:output ratio of N:1, output tokens = total/(N+1), not total/N. This ensures output + input = total exactly.

2. **Cache write pricing has two tiers**: 5m and 1h durations with different prices. The calculator defaults to 1h but allows selection. Both are stored in MODEL_PRICING dict as `cache_write_5m` and `cache_write_1h`.

3. **Plot mode uses contour lines**: The threshold parameter draws a red contour line at that cost level on the heatmap, not just a color boundary.

4. **HTML is fully standalone**: All JavaScript and CSS are inline. No external dependencies, CDNs, or build process. Can be opened directly in browser.

5. **Batch mode generates two CSVs**: `cost_summary.csv` (compact view) and `cost_detailed.csv` (full breakdown). Both are overwritten on each run.

6. **Model pricing is hardcoded**: No external API calls or config files. All model prices are in VENDOR_PRICING (multi-vendor) or MODEL_PRICING (Claude-only) dicts.

7. **Multi-vendor calculator has vendor-specific UI**: Claude shows cache duration selector, Gemini shows prompt length selector, OpenAI shows neither. UI elements toggle based on vendor selection.

8. **Gemini has tiered pricing**: Different prices for prompts ≤128K vs >128K tokens. This affects input, output, and cache pricing.

9. **Free tier indicators**: Gemini Flash models have free tiers. Calculator shows notice but calculates paid tier costs for comparison.

10. **Three different cache models**: Claude (duration-based), OpenAI (simple cached/uncached), Gemini (tiered by prompt length + storage).