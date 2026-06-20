"""Local pricing.json load/save/merge helpers."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from satisfaction_store import apply_satisfaction

DEFAULT_PRICING_FILE = Path(__file__).parent / "pricing.json"

FETCHABLE_VENDORS = [
    "claude",
    "openai",
    "gemini",
    "deepseek",
    "qwen",
    "kimi",
    "grok",
    "mistral",
    "ibm_granite",
    "meta_llama",
    "glm",
    "amazon_q",
    "github_copilot",
    "cursor",
    "tabnine",
    "replit",
    "bigcode",
]

# Company / platform names only — never model or product names (those live under models).
PROVIDER_NAMES: dict[str, str] = {
    "claude": "Anthropic",
    "openai": "OpenAI",
    "gemini": "Google",
    "deepseek": "DeepSeek",
    "qwen": "Alibaba",
    "kimi": "Moonshot AI",
    "grok": "xAI",
    "mistral": "Mistral AI",
    "ibm_granite": "IBM",
    "meta_llama": "Meta",
    "glm": "Z.ai",
    "amazon_q": "Amazon",
    "github_copilot": "GitHub",
    "cursor": "Cursor",
    "tabnine": "Tabnine",
    "replit": "Replit",
    "bigcode": "BigCode",
}


def ensure_provider_names(data: dict[str, Any]) -> dict[str, Any]:
    """Attach provider_name to each vendor entry when missing."""
    vendors = data.get("vendors")
    if not isinstance(vendors, dict):
        return data

    for vendor_key, vendor_data in vendors.items():
        if not isinstance(vendor_data, dict):
            continue
        if not vendor_data.get("provider_name"):
            vendor_data["provider_name"] = PROVIDER_NAMES.get(
                vendor_key,
                vendor_key.replace("_", " ").title(),
            )
    return data


def load_pricing(path: Path | str = DEFAULT_PRICING_FILE) -> dict[str, Any]:
    """Load pricing data from disk; return empty scaffold if missing."""
    pricing_path = Path(path)
    if not pricing_path.exists():
        return _empty_pricing()
    with open(pricing_path, encoding="utf-8") as handle:
        return json.load(handle)


def save_pricing(
    data: dict[str, Any],
    path: Path | str = DEFAULT_PRICING_FILE,
    verbose: bool = False,
) -> None:
    """Persist pricing data to disk as JSON and browser-friendly JS."""
    pricing_path = Path(path)
    data = apply_satisfaction(ensure_provider_names(deepcopy(data)))
    with open(pricing_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)

    js_path = pricing_path.with_name("pricing-data.js")
    with open(js_path, "w", encoding="utf-8") as handle:
        handle.write("// Auto-generated from pricing.json — do not edit by hand\n")
        handle.write("window.PRICING_DATA = ")
        json.dump(data, handle, ensure_ascii=False)
        handle.write(";\n")

    if verbose:
        print(f"Saved pricing data to {pricing_path}")
        print(f"Saved browser bundle to {js_path}")


def _empty_pricing() -> dict[str, Any]:
    return {
        "last_updated": None,
        "version": "1.1",
        "source": "Automated fetch from vendor websites",
        "vendors": {},
    }


def merge_vendor_data(
    existing: dict[str, Any] | None,
    fetched: dict[str, Any] | None,
) -> dict[str, Any]:
    """
    Merge fetched vendor payload into existing vendor entry.
    Preserves vendor-level notes/urls and model-level notes when not re-fetched.
    """
    existing = existing or {}
    if not fetched:
        return deepcopy(existing)

    merged: dict[str, Any] = deepcopy(existing)
    for key, value in fetched.items():
        if key == "models":
            continue
        merged[key] = value

    existing_models = existing.get("models", {})
    fetched_models = fetched.get("models", {})
    merged_models: dict[str, Any] = {}

    for model_name, model_data in fetched_models.items():
        prior = existing_models.get(model_name, {})
        entry = deepcopy(prior)
        entry.update(model_data)
        merged_models[model_name] = entry

    merged["models"] = merged_models
    return merged


def build_update_result(
    current: dict[str, Any],
    vendor_results: dict[str, tuple[bool, dict[str, Any]]],
) -> dict[str, Any]:
    """Build full pricing document after vendor updates."""
    vendors = deepcopy(current.get("vendors", {}))
    success_count = 0

    for vendor, (success, payload) in vendor_results.items():
        if success:
            success_count += 1
            vendors[vendor] = merge_vendor_data(vendors.get(vendor), payload)
        else:
            vendors[vendor] = vendors.get(vendor, {})

    attempted = len(vendor_results)
    result = deepcopy(current)
    result.update(
        {
            "version": current.get("version", "1.1"),
            "source": "Automated fetch from vendor websites",
            "update_summary": {
                "vendors_attempted": attempted,
                "vendors_successful": success_count,
                "vendors_failed": attempted - success_count,
            },
            "vendors": vendors,
        }
    )
    if success_count > 0:
        result["last_updated"] = datetime.now(timezone.utc).isoformat()
    return result
