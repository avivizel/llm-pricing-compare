# Pricing Update System Guide

This guide explains how to update pricing data from vendor websites.

## Overview

The pricing update system consists of:
- **`pricing.json`** - Central pricing data file (loaded by HTML calculators)
- **`update_pricing.py`** - Main update script
- **`fetchers/`** - Vendor-specific web scrapers
  - `claude_fetcher.py` - Fetches from https://www.anthropic.com/pricing
  - `openai_fetcher.py` - Fetches from https://openai.com/api/pricing/
  - `gemini_fetcher.py` - Fetches from https://ai.google.dev/pricing

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `requests` - For HTTP requests
- `beautifulsoup4` - For HTML parsing

### 2. Run the Update Script

```bash
# Update all vendors
python update_pricing.py --verbose

# Update specific vendor only
python update_pricing.py --vendor claude --verbose
python update_pricing.py --vendor openai --verbose
python update_pricing.py --vendor gemini --verbose
```

### 3. Verify the Update

Check `pricing.json` to see the updated pricing data and timestamp.

## How It Works

```
┌─────────────────────────────────────────────────┐
│  1. Run update_pricing.py                       │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  2. Fetchers scrape vendor websites             │
│     • claude_fetcher.py                         │
│     • openai_fetcher.py                         │
│     • gemini_fetcher.py                         │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  3. pricing.json is updated with new data       │
│     • Timestamp added                           │
│     • Old data preserved if fetch fails         │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│  4. HTML calculators load pricing.json          │
│     • index.html (Claude only)                  │
│     • index-multi-vendor.html (All vendors)     │
└─────────────────────────────────────────────────┘
```

## Command-Line Options

```bash
python update_pricing.py [OPTIONS]

Options:
  --verbose, -v          Show detailed output
  --vendor VENDOR        Update specific vendor: claude, openai, gemini, or all (default: all)
  --output FILE, -o      Output file path (default: pricing.json)
  -h, --help            Show help message
```

## Examples

### Update All Vendors with Verbose Output
```bash
python update_pricing.py --verbose
```

Output:
```
🤖 AI API Pricing Update Script
Output file: pricing.json

============================================================
Fetching CLAUDE pricing...
============================================================
  Fetching from: https://www.anthropic.com/pricing
  Status: 200
  ⚠ Using placeholder parser - needs customization for real website
✗ Failed to fetch claude pricing

============================================================
Update Summary:
============================================================
✓ Successfully updated: 0/3 vendors
✗ Failed: 3 vendors
📅 Last updated: 2026-06-20T09:00:00Z
💾 Saved to: pricing.json
```

### Update Only Claude Pricing
```bash
python update_pricing.py --vendor claude -v
```

### Save to Different File
```bash
python update_pricing.py --output pricing-backup.json
```

## Customizing the Fetchers

The fetchers are currently **placeholders** that need to be customized based on the actual HTML structure of each vendor's pricing page.

### Steps to Customize a Fetcher:

1. **Inspect the pricing page** in your browser:
   - Right-click → Inspect Element
   - Find the HTML elements containing pricing data
   - Note the CSS classes, IDs, or structure

2. **Update the fetcher code**:
   - Open the relevant fetcher file (e.g., `fetchers/claude_fetcher.py`)
   - Replace the placeholder parsing logic with actual selectors
   - Test with `python fetchers/claude_fetcher.py`

3. **Example parsing logic**:
```python
# Find pricing table
table = soup.find('table', class_='pricing-table')

# Extract model rows
for row in table.find_all('tr')[1:]:  # Skip header
    cols = row.find_all('td')
    model_name = cols[0].text.strip()
    base_input = parse_price(cols[1].text)
    output = parse_price(cols[2].text)
    # ... etc
```

## Fallback Behavior

If fetching fails:
- The script preserves existing pricing data in `pricing.json`
- HTML calculators fall back to hardcoded pricing if `pricing.json` is missing
- No data is lost

## Troubleshooting

### "Could not import fetchers" Error
```bash
# Make sure you're in the correct directory
cd claude-code-cost-analysis
python update_pricing.py
```

### "Failed to fetch pricing" (Expected)
This is normal until you customize the fetchers with actual parsing logic. The fetchers are currently placeholders.

### Pricing Not Updating in Browser
- Clear browser cache (Ctrl+F5)
- Check browser console for errors
- Verify `pricing.json` exists and is valid JSON

### Website Structure Changed
If a vendor changes their pricing page structure:
1. Inspect the new HTML structure
2. Update the corresponding fetcher
3. Test with `python fetchers/[vendor]_fetcher.py`
4. Run the full update script

## Maintenance Schedule

Recommended update frequency:
- **Weekly**: For production use
- **Monthly**: For personal projects
- **On-demand**: When you notice pricing discrepancies

## Security Notes

- The fetchers use standard HTTP requests (no authentication needed)
- No API keys or credentials are required
- All data is public pricing information
- Respects website terms of service

## Future Enhancements

Potential improvements:
- [ ] Automated scheduling (cron job)
- [ ] Email notifications on price changes
- [ ] Price history tracking
- [ ] Diff viewer for price changes
- [ ] API endpoints for real-time pricing

## Support

If you encounter issues:
1. Check that dependencies are installed: `pip list | grep -E "requests|beautifulsoup4"`
2. Verify you're in the correct directory
3. Run with `--verbose` flag for detailed output
4. Check the fetcher files for TODO comments

## License

Same as the main project (MIT License).