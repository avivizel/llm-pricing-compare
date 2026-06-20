"""Load and merge LLM satisfaction data from llms 2.pdf into pricing models."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

DEFAULT_SATISFACTION_FILE = Path(__file__).parent / "satisfaction.json"


def load_satisfaction(path: Path | str = DEFAULT_SATISFACTION_FILE) -> dict[str, Any]:
    """Load satisfaction reference data."""
    satisfaction_path = Path(path)
    if not satisfaction_path.exists():
        return {"vendor_defaults": {}, "model_overrides": {}}
    with open(satisfaction_path, encoding="utf-8") as handle:
        return json.load(handle)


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

    entry["source"] = satisfaction.get("source", "llms 2.pdf")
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
    notes["satisfaction_source"] = satisfaction.get("source", "llms 2.pdf")
    return result
