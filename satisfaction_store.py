"""Load and merge LLM satisfaction data into pricing models."""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_SATISFACTION_FILE = Path(__file__).parent / "satisfaction.json"
DEFAULT_SOURCE = "llms 2.pdf"


def load_satisfaction(path: Path | str = DEFAULT_SATISFACTION_FILE) -> dict[str, Any]:
    """Load satisfaction reference data."""
    satisfaction_path = Path(path)
    if not satisfaction_path.exists():
        return {"vendor_defaults": {}, "model_overrides": {}}
    with open(satisfaction_path, encoding="utf-8") as handle:
        return json.load(handle)


def save_satisfaction(
    data: dict[str, Any],
    path: Path | str = DEFAULT_SATISFACTION_FILE,
    verbose: bool = False,
) -> None:
    """Persist satisfaction reference data to disk."""
    satisfaction_path = Path(path)
    with open(satisfaction_path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
    if verbose:
        print(f"Saved satisfaction data to {satisfaction_path}")


def _merge_entry(existing: dict[str, Any], fetched: dict[str, Any]) -> dict[str, Any]:
    """Merge a single vendor or model satisfaction entry."""
    merged = deepcopy(existing)
    merged.update(fetched)
    return merged


def merge_satisfaction(
    existing: dict[str, Any],
    fetched: dict[str, Any],
) -> dict[str, Any]:
    """
    Merge fetched satisfaction partials into existing data.

    Fetched vendor_defaults and model_overrides overwrite per-key fields only;
    vendors/models not present in fetched data are preserved unchanged.
    """
    result = deepcopy(existing)

    for vendor_key, entry in fetched.get("vendor_defaults", {}).items():
        prior = result.setdefault("vendor_defaults", {}).get(vendor_key, {})
        result["vendor_defaults"][vendor_key] = _merge_entry(prior, entry)

    for vendor_key, models in fetched.get("model_overrides", {}).items():
        vendor_overrides = result.setdefault("model_overrides", {}).setdefault(vendor_key, {})
        for model_name, entry in models.items():
            prior = vendor_overrides.get(model_name, {})
            vendor_overrides[model_name] = _merge_entry(prior, entry)

    if fetched.get("source"):
        result["source"] = fetched["source"]
    if fetched.get("source_url"):
        result["source_url"] = fetched["source_url"]
    if fetched.get("sources"):
        result["sources"] = deepcopy(fetched["sources"])

    return result


def merge_satisfaction_results(
    existing: dict[str, Any],
    source_results: dict[str, tuple[bool, dict[str, Any] | None]],
) -> dict[str, Any]:
    """
    Merge multiple fetcher results into satisfaction data.

    Each successful fetcher contributes its partial data and a sources entry.
    """
    result = deepcopy(existing)
    sources: list[dict[str, str]] = list(existing.get("sources", []))
    source_labels: list[str] = []
    success_count = 0

    for source_key, (success, payload) in source_results.items():
        if not success or not payload:
            continue
        success_count += 1
        result = merge_satisfaction(result, payload)

        name = payload.get("source") or source_key
        url = payload.get("source_url", "")
        source_labels.append(name)
        if url and not any(s.get("url") == url for s in sources):
            sources.append({"name": name, "url": url})

    if success_count > 0:
        result["updated"] = datetime.now(timezone.utc).isoformat()
        if source_labels:
            result["source"] = " + ".join(source_labels)
        if sources:
            result["sources"] = sources

    return result


def satisfaction_for_model(
    vendor_key: str,
    model_name: str,
    satisfaction: dict[str, Any],
) -> dict[str, Any] | None:
    """Resolve satisfaction entry for a vendor/model pair."""
    overrides = satisfaction.get("model_overrides", {}).get(vendor_key, {})
    if model_name in overrides:
        entry = deepcopy(overrides[model_name])
    elif vendor_key in satisfaction.get("vendor_defaults", {}):
        entry = deepcopy(satisfaction["vendor_defaults"][vendor_key])
    else:
        return None

    if "source" not in entry:
        entry["source"] = satisfaction.get("source", DEFAULT_SOURCE)
    if "source_url" not in entry and satisfaction.get("source_url"):
        entry["source_url"] = satisfaction["source_url"]
    return entry


def apply_satisfaction(
    pricing_data: dict[str, Any],
    satisfaction: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Attach satisfaction fields to every model in pricing data."""
    satisfaction = satisfaction or load_satisfaction()
    result = deepcopy(pricing_data)
    vendors = result.get("vendors", {})

    for vendor_key, vendor_data in vendors.items():
        if not isinstance(vendor_data, dict):
            continue
        models = vendor_data.get("models", {})
        if not isinstance(models, dict):
            continue
        for model_name, model_data in models.items():
            if not isinstance(model_data, dict):
                continue
            entry = satisfaction_for_model(vendor_key, model_name, satisfaction)
            if entry:
                model_data["satisfaction"] = entry

    notes = result.setdefault("notes", {})
    notes["satisfaction_source"] = satisfaction.get("source", DEFAULT_SOURCE)
    if satisfaction.get("sources"):
        notes["satisfaction_sources"] = deepcopy(satisfaction["sources"])
    elif satisfaction.get("source_url"):
        notes["satisfaction_sources"] = [
            {
                "name": satisfaction.get("source", DEFAULT_SOURCE),
                "url": satisfaction["source_url"],
            }
        ]
    return result
