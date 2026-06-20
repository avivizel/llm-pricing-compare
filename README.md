# Multi-Vendor AI API Cost Calculator

A comprehensive tool to calculate API costs for Claude, OpenAI, and Gemini with 1 million tokens, supporting different models, cache hit rates, and input/output ratios.

## 🚀 How to Run

### Option 1: Web Version (Easiest - No Installation Required)

**Multi-Vendor Calculator (Claude, OpenAI, Gemini):**
```bash
open index-multi-vendor.html  # macOS
xdg-open index-multi-vendor.html  # Linux
start index-multi-vendor.html  # Windows
```

**Claude-Only Calculator:**
```bash
open index.html  # macOS
xdg-open index.html  # Linux
start index.html  # Windows
```

Both calculators open in your browser. No installation, no dependencies needed!

### Option 2: Command-Line Version

**First, install required libraries (one-time setup):**
```bash
pip3 install pandas numpy matplotlib
```

**Then run the calculator:**
```bash
# Interactive mode (asks for vendor, model, and preferences)
python3 cost_calculator.py

# Batch mode - Claude
python3 cost_calculator.py --batch claude "Sonnet 4" 1h

# Batch mode - OpenAI
python3 cost_calculator.py --batch openai "GPT-5.4"

# Batch mode - Gemini
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" small

# Generate threshold analysis plot - Claude
python3 cost_calculator.py --plot claude "Sonnet 4" 1h 1.25

# Generate threshold analysis plot - OpenAI
python3 cost_calculator.py --plot openai "GPT-5.4" "" 1.25

# Generate threshold analysis plot - Gemini
python3 cost_calculator.py --plot gemini "Gemini 3.1 Pro" large 1.25
```

---

## 🔄 Updating Pricing Data

The calculators now support **automatic pricing updates** from vendor websites!

### Quick Update
```bash
# Install dependencies (one-time)
pip install -r requirements.txt

# Update all vendor pricing
python update_pricing.py --verbose
```

The pricing data is stored in `pricing.json` and automatically loaded by the web calculators. For detailed instructions, see [PRICING_UPDATE_GUIDE.md](PRICING_UPDATE_GUIDE.md).

**Note**: The fetchers are currently placeholders and need to be customized based on each vendor's actual website structure. Until then, the system uses the baseline pricing data.

---

## Features

- 🌐 **Multi-Vendor Web Calculator**: Compare costs across Claude, OpenAI, and Gemini in one interface
- 🌐 **Claude-Only Web Calculator**: Original standalone calculator for Claude models
- 💻 **Command-Line Version**: Python script supporting all three vendors with batch mode
- 📊 **Multiple Vendors & Models**:
  - **Claude**: Opus, Sonnet, Haiku (with 5m/1h cache duration)
  - **OpenAI**: GPT-5.5, GPT-5.4, GPT-5.4 mini (simple cached/uncached)
  - **Gemini**: 3.5 Flash, 3.1 Flash-Lite, 3.1 Pro (with ≤128K / >128K prompt tiers)
- ⚙️ **Vendor-Specific Options**:
  - Claude: Cache duration (5m/1h)
  - Gemini: Prompt length tiers (small/large)
  - OpenAI: Simple cached/uncached model
- 📈 **Detailed Breakdown**: Token distribution and cost breakdown for all vendors
- 📉 **Threshold Analysis Plot**: Visual heatmap with $1.25 threshold line (customizable)

## Quick Start

### Multi-Vendor Web Calculator (Recommended)

1. Open `index-multi-vendor.html` in your web browser
2. Select vendor (Claude/OpenAI/Gemini)
3. Select model from vendor's available models
4. Enter cache hit rate (default: 75%)
5. Enter input:output ratio (default: 80:1)
6. Configure vendor-specific options:
   - **Claude**: Cache duration (5m/1h)
   - **Gemini**: Prompt length (≤128K / >128K)
   - **OpenAI**: No additional options
7. Click "Calculate Cost"

**Or simply open it directly:**
```bash
open index-multi-vendor.html  # macOS
```

### Claude-Only Web Calculator

For Claude-specific calculations, use the original calculator:
```bash
open index.html  # macOS
```

### Command-Line Version

#### Interactive Mode (Single Calculation)

```bash
python3 cost_calculator.py
```

Follow the prompts to:
1. Select vendor (Claude/OpenAI/Gemini)
2. Select model from vendor's available models
3. Enter cache hit rate (default: 75%)
4. Enter input:output ratio (default: 80:1)
5. Configure vendor-specific options:
   - **Claude**: Cache duration (5m/1h, default: 1h)
   - **Gemini**: Prompt length (small/large, default: small)
   - **OpenAI**: No additional options

#### Batch Mode (All Scenarios)

Generate comprehensive tables for all cache hit rates and input/output ratios:

**Claude:**
```bash
python3 cost_calculator.py --batch claude "Sonnet 4" 1h
python3 cost_calculator.py --batch claude "Haiku 4.5" 5m
```

**OpenAI:**
```bash
python3 cost_calculator.py --batch openai "GPT-5.4"
python3 cost_calculator.py --batch openai "GPT-5.4 mini"
```

**Gemini:**
```bash
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" small
python3 cost_calculator.py --batch gemini "Gemini 3.1 Pro" large
```

This will:
- Display summary and detailed cost tables
- Save results to `cost_summary.csv` and `cost_detailed.csv`
- Show key insights (cheapest/most expensive scenarios)

#### Plot Mode (Threshold Analysis)

Generate a visual heatmap showing cost across different cache hit rates and input/output ratios with a $1.25 threshold line:

**Claude:**
```bash
python3 cost_calculator.py --plot claude "Sonnet 4" 1h 1.25
python3 cost_calculator.py --plot claude "Haiku 4.5" 5m 0.50
```

**OpenAI:**
```bash
python3 cost_calculator.py --plot openai "GPT-5.4" "" 1.25
python3 cost_calculator.py --plot openai "GPT-5.4 mini" "" 0.75
```

**Gemini:**
```bash
python3 cost_calculator.py --plot gemini "Gemini 3.1 Pro" small 1.25
python3 cost_calculator.py --plot gemini "Gemini 3.1 Pro" large 2.00
```

The plot shows:
- **X-axis**: Cache hit rate (50% to 100%)
- **Y-axis**: Input:Output ratio (0 to 350)
- **Color**: Cost (green = low, yellow = medium, red = high)
- **Red contour line**: Your specified cost threshold (default $1.25)
- Saved as PNG file: `threshold_analysis_[vendor]_[model]_[option].png`

## Files

- **`index-multi-vendor.html`** - Multi-vendor web calculator (Claude, OpenAI, Gemini)
- **`index.html`** - Claude-only web calculator (original version)
- **`cost_calculator.py`** - Multi-vendor Python command-line calculator
- **`claude-api-price.csv`** - Claude API pricing data
- **`how-to-calculate.md`** - Detailed explanation of cost calculation methodology
- **`AGENTS.md`** - Implementation details and non-obvious behaviors

## Supported Models

### Claude (Anthropic)
- Opus: 4.7, 4.6, 4.5
- Sonnet: 4.6, 4.5, 4
- Haiku: 4.5, 3.5, 3

### OpenAI (GPT)
- GPT-5.5
- GPT-5.4
- GPT-5.4 mini

### Google Gemini
- Gemini 3.5 Flash (FREE tier available)
- Gemini 3.1 Flash-Lite (FREE tier available)
- Gemini 3.1 Pro

## Default Values

- **Vendor**: Claude (Anthropic)
- **Model**: Sonnet 4 (Claude), GPT-5.5 (OpenAI), Gemini 3.5 Flash (Gemini)
- **Cache Hit Rate**: 75%
- **Input:Output Ratio**: 80:1
- **Cache Duration** (Claude): 1 hour
- **Prompt Length** (Gemini): small (≤128K tokens)
- **Total Tokens**: 1,000,000
- **Plot Threshold**: $1.25

## Understanding the Results

### Token Distribution
- **Output Tokens**: Tokens generated by Claude
- **Input Tokens**: Tokens sent to Claude (context + prompt)
- **Cache Hits**: Input tokens retrieved from cache (cheaper)
- **Cache Writes**: Input tokens written to cache (more expensive)

### Cost Breakdown
- **Output Cost**: Cost of generated tokens
- **Cache Hit Cost**: Cost of cached input tokens (90% cheaper than writes)
- **Cache Write Cost**: Cost of writing new tokens to cache
- **Total Cost**: Sum of all costs for 1M tokens

## Example Scenarios

### Scenario 1: Claude High Cache Hit Rate (95%)
- **Vendor**: Claude
- **Model**: Sonnet 4
- **Ratio**: 100:1
- **Cache Duration**: 1h
- **Result**: ~$0.46 per 1M tokens

### Scenario 2: OpenAI Moderate Cache (75%)
- **Vendor**: OpenAI
- **Model**: GPT-5.4
- **Ratio**: 100:1
- **Result**: ~$0.90 per 1M tokens

### Scenario 3: Gemini Budget Option
- **Vendor**: Gemini
- **Model**: Gemini 3.1 Pro
- **Ratio**: 200:1
- **Cache Hit**: 95%
- **Prompt Length**: small
- **Result**: ~$0.35 per 1M tokens

### Scenario 4: Claude Budget Option
- **Vendor**: Claude
- **Model**: Haiku 4.5
- **Ratio**: 200:1
- **Cache Hit**: 95%
- **Cache Duration**: 1h
- **Result**: ~$0.21 per 1M tokens

## Tips for Cost Optimization

1. **Maximize Cache Hits**: Reuse context across requests (all vendors)
2. **Optimize Ratio**: Higher input:output ratios are generally cheaper
3. **Choose Right Vendor & Model**:
   - **Claude**: Haiku for simple tasks, Sonnet for balanced, Opus for complex
   - **OpenAI**: GPT-5.4 mini for simple, GPT-5.4 for balanced, GPT-5.5 for complex
   - **Gemini**: Flash-Lite for simple (FREE), Flash for balanced (FREE), Pro for complex
4. **Vendor-Specific Optimizations**:
   - **Claude**: Use 5m cache for short jobs, 1h cache for longer sessions
   - **Gemini**: Keep prompts ≤128K tokens when possible for lower pricing
   - **OpenAI**: Maximize cache reuse with their simple cached/uncached model
5. **Consider Free Tiers**: Gemini Flash models offer free tiers for development/testing

## Requirements

### Web Version
- Any modern web browser (Chrome, Firefox, Safari, Edge)
- No installation required
- Works offline (all code is inline)

### Command-Line Version
- Python 3.6+
- Required libraries: `pip3 install pandas numpy matplotlib`

## Vendor-Specific Cache Models

### Claude (Duration-Based)
- **5-minute cache**: Lower cost, shorter TTL
- **1-hour cache**: Higher cost, longer TTL
- Cache write prices vary by duration

### OpenAI (Simple Cached/Uncached)
- **Cached input**: 90% cheaper than base input
- **Base input**: Standard pricing for uncached tokens
- No duration options

### Gemini (Tiered by Prompt Length)
- **Small prompts** (≤128K): Lower pricing tier
- **Large prompts** (>128K): Higher pricing tier
- Different prices for input, output, and cache per tier

## License

MIT License - Feel free to use and modify as needed.