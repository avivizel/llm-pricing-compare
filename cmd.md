# Command Reference - Multi-Vendor AI API Cost Calculator

Quick reference for all command-line operations.

## Interactive Mode

Run the calculator interactively with prompts for all options:

```bash
python3 cost_calculator.py
```

Follow the prompts to:
1. Select vendor (Claude/OpenAI/Gemini)
2. Select model from vendor's available models
3. Enter cache hit rate (default: 75%)
4. Enter input:output ratio (default: 80:1)
5. Configure vendor-specific options

---

## Batch Mode

Generate comprehensive cost tables for all scenarios.

### Claude Examples

```bash
# Sonnet 4 with 1-hour cache
python3 cost_calculator.py --batch claude "Sonnet 4" 1h

# Haiku 4.5 with 5-minute cache (budget option)
python3 cost_calculator.py --batch claude "Haiku 4.5" 5m

# Opus 4.7 with 1-hour cache (premium option)
python3 cost_calculator.py --batch claude "Opus 4.7" 1h
```

### OpenAI Examples

```bash
# GPT-5.4 (balanced option)
python3 cost_calculator.py --batch openai "GPT-5.4"

# GPT-5.4 mini (budget option)
python3 cost_calculator.py --batch openai "GPT-5.4 mini"

# GPT-5.5 (premium option)
python3 cost_calculator.py --batch openai "GPT-5.5"
```

### Gemini Examples

```bash
# Gemini 3.1 Pro with small prompts (≤128K tokens)
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" small

# Gemini 3.1 Pro with large prompts (>128K tokens)
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" large

# Gemini 3.5 Flash with small prompts (FREE tier available)
python3 cost_calculator.py --batch gemini "Gemini 3.5 Flash" small

# Gemini 3.1 Flash-Lite with small prompts (FREE tier, budget option)
python3 cost_calculator.py --batch gemini "Gemini 3.1 Flash-Lite" small
```

**Output:**
- Displays summary and detailed cost tables
- Saves to `cost_summary.csv` and `cost_detailed.csv`
- Shows key insights (cheapest/most expensive scenarios)

---

## Plot Mode (Threshold Analysis)

Generate visual heatmaps with customizable cost thresholds.

### Claude Examples

```bash
# Sonnet 4 with 1-hour cache and $1.25 threshold
python3 cost_calculator.py --plot claude "Sonnet 4" 1h 1.25

# Haiku 4.5 with 5-minute cache and $0.50 threshold (budget)
python3 cost_calculator.py --plot claude "Haiku 4.5" 5m 0.50

# Opus 4.7 with 1-hour cache and $2.50 threshold (premium)
python3 cost_calculator.py --plot claude "Opus 4.7" 1h 2.50
```

**Output:** `threshold_analysis_claude_[Model]_[Duration].png`

### OpenAI Examples

```bash
# GPT-5.4 with $1.25 threshold
python3 cost_calculator.py --plot openai "GPT-5.4" "" 1.25

# GPT-5.4 mini with $0.75 threshold (budget)
python3 cost_calculator.py --plot openai "GPT-5.4 mini" "" 0.75

# GPT-5.5 with $2.00 threshold (premium)
python3 cost_calculator.py --plot openai "GPT-5.5" "" 2.00
```

**Note:** OpenAI requires empty string `""` for the vendor option parameter.

**Output:** `threshold_analysis_openai_[Model].png`

### Gemini Examples

```bash
# Gemini 3.1 Pro with large prompts and $1.25 threshold
python3 cost_calculator.py --plot gemini "Gemini 3.1 Pro" large 1.25

# Gemini 3.1 Pro with small prompts and $1.25 threshold
python3 cost_calculator.py --plot gemini "Gemini 3.1 Pro" small 1.25

# Gemini 3.5 Flash with small prompts and $1.00 threshold (FREE tier)
python3 cost_calculator.py --plot gemini "Gemini 3.5 Flash" small 1.00

# Gemini 3.1 Flash-Lite with small prompts and $0.50 threshold (budget)
python3 cost_calculator.py --plot gemini "Gemini 3.1 Flash-Lite" small 0.50
```

**Output:** `threshold_analysis_gemini_[Model]_[PromptLength].png`

---

## Plot Features

All generated plots include:
- **X-axis**: Cache hit rate (50% to 100%)
- **Y-axis**: Input:Output ratio (0 to 350)
- **Color coding**: 
  - Green = Below threshold (cost-effective)
  - Yellow = Near threshold (moderate cost)
  - Red = Above threshold (expensive)
- **Red contour line**: Marks your specified cost threshold
- **Resolution**: 300 DPI for high-quality output
- **Format**: PNG image file

---

## Command Syntax Reference

### Batch Mode Syntax
```bash
python3 cost_calculator.py --batch <vendor> <model> [vendor_option]
```

- `<vendor>`: claude, openai, or gemini
- `<model>`: Model name (use quotes if it contains spaces)
- `[vendor_option]`: 
  - Claude: `5m` or `1h` (cache duration)
  - OpenAI: Not required
  - Gemini: `small` or `large` (prompt length tier)

### Plot Mode Syntax
```bash
python3 cost_calculator.py --plot <vendor> <model> [vendor_option] [threshold]
```

- `<vendor>`: claude, openai, or gemini
- `<model>`: Model name (use quotes if it contains spaces)
- `[vendor_option]`: 
  - Claude: `5m` or `1h` (cache duration)
  - OpenAI: `""` (empty string required)
  - Gemini: `small` or `large` (prompt length tier)
- `[threshold]`: Cost threshold in dollars (default: 1.25)

---

## Quick Comparison Commands

Compare costs across vendors for similar use cases:

```bash
# Budget options comparison
python3 cost_calculator.py --batch claude "Haiku 4.5" 5m
python3 cost_calculator.py --batch openai "GPT-5.4 mini"
python3 cost_calculator.py --batch gemini "Gemini 3.1 Flash-Lite" small

# Balanced options comparison
python3 cost_calculator.py --batch claude "Sonnet 4" 1h
python3 cost_calculator.py --batch openai "GPT-5.4"
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" small

# Premium options comparison
python3 cost_calculator.py --batch claude "Opus 4.7" 1h
python3 cost_calculator.py --batch openai "GPT-5.5"
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" large
```

---

## Tips

1. **Use quotes** around model names with spaces: `"Sonnet 4"`, `"GPT-5.4 mini"`
2. **OpenAI requires empty string** for vendor option in plot mode: `""`
3. **Threshold values** are in dollars (e.g., `1.25` = $1.25)
4. **Output files** are saved in the current directory
5. **CSV files** are overwritten on each batch run
6. **PNG files** use descriptive names based on vendor, model, and options