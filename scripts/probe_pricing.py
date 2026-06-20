#!/usr/bin/env python3
import re
import requests
from bs4 import BeautifulSoup

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# OpenAI: inspect h3 sections
r = requests.get("https://openai.com/api/pricing/", headers=headers, timeout=30)
soup = BeautifulSoup(r.text, "html.parser")
for h in soup.find_all("h3"):
    name = h.get_text(strip=True)
    if not name.startswith("GPT-5"):
        continue
    block = []
    node = h
    for _ in range(12):
        node = node.find_next()
        if node is None or (node.name == "h3" and node is not h):
            break
        t = node.get_text(" ", strip=True)
        if t:
            block.append(t)
    print("MODEL:", name)
    print("  BLOCK:", block[:8])
    print()

# Gemini: inspect tables under headings
r = requests.get("https://ai.google.dev/pricing", headers=headers, timeout=30)
soup = BeautifulSoup(r.text, "html.parser")
for h in soup.find_all(["h2", "h3"]):
    name = h.get_text(strip=True)
    if not name.startswith("Gemini 3"):
        continue
    print("HDR:", name)
    table = h.find_next("table")
    if table:
        for row in table.find_all("tr")[:8]:
            print(" ", [c.get_text(" ", strip=True) for c in row.find_all(["th", "td"])])
    print()
