"""Vendor pricing fetchers."""

from fetchers.claude_fetcher import fetch_claude_pricing
from fetchers.deepseek_fetcher import fetch_deepseek_pricing
from fetchers.gemini_fetcher import fetch_gemini_pricing
from fetchers.openai_fetcher import fetch_openai_pricing
from fetchers.subscription_fetcher import (
    fetch_amazon_q_pricing,
    fetch_cursor_pricing,
    fetch_github_copilot_pricing,
    fetch_replit_pricing,
    fetch_tabnine_pricing,
)

VENDOR_FETCHERS = {
    "claude": fetch_claude_pricing,
    "openai": fetch_openai_pricing,
    "gemini": fetch_gemini_pricing,
    "deepseek": fetch_deepseek_pricing,
    "github_copilot": fetch_github_copilot_pricing,
    "cursor": fetch_cursor_pricing,
    "tabnine": fetch_tabnine_pricing,
    "replit": fetch_replit_pricing,
    "amazon_q": fetch_amazon_q_pricing,
}
