#!/usr/bin/env python3
import re
import requests
from bs4 import BeautifulSoup

IBM_PRICING_URL = "https://www.ibm.com/products/watsonx-ai/pricing"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

r = requests.get(IBM_PRICING_URL, headers=headers, timeout=30)
print("status", r.status_code)

# Known model slugs from IBM watsonx pricing page
KNOWN_MODELS = {
    "granite-4-h-small": {"input": 0.0636, "output": 0.265},
    "granite-4-h-tiny": None,
    "granite-4-h-micro": None,
    "granite-3-8b-instruct (v3.1)": {"input": 0.20, "output": 0.20},
    "granite-3-2b-instruct": {"input": 0.10, "output": 0.10},
    "granite-3-3-8b-instruct": {"input": 0.20, "output": 0.20},
    "granite-8b-code-instruct": {"input": 0.20, "output": 0.20},
    "granite-guardian-3-8b (v3.1)": {"input": 0.212, "output": 0.212},
    "granite-vision-3-3-2b": {"input": 0.10, "output": 0.10},
    "granite-timeseries-ttm-r2": {"input": 0.1378, "output": 0.4028},
}

for slug in KNOWN_MODELS:
    if slug.replace(" ", "").replace("(", "").replace(")", "") in r.text.replace(" ", ""):
        print("found slug in html:", slug)

# Parse price mentions near granite slugs from visible text blocks
text = BeautifulSoup(r.text, "html.parser").get_text("\n", strip=True)
for line in text.split("\n"):
    lower = line.lower()
    if "granite" in lower and ("usd" in lower or "$" in lower or "0." in lower):
        print("LINE:", line[:200])
