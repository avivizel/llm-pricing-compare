"""API helpers for flattening pricing data into model rows."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pricing_store import DEFAULT_PRICING_FILE, PROVIDER_NAMES, ensure_provider_names

PRICING_FIELDS = (
    "base_input",
    "output",
    "cache_hit",
    "cache_write_5m",
    "cache_write_1h",
    "input_small",
    "input_large",
    "output_small",
    "output_large",
    "subscription",
    "unit",
)


def _is_pricing_model(model_data: Any) -> bool:
    if not isinstance(model_data, dict):
        return False
    return any(
        key in model_data
        for key in (
            "subscription",
            "base_input",
            "input_small",
            "input",
        )
    )


def list_models(pricing: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten vendors.models into API rows (the requests equivalent)."""
    pricing = ensure_provider_names(pricing)
    vendors = pricing.get("vendors")
    if not isinstance(vendors, dict):
        return []

    rows: list[dict[str, Any]] = []
    for vendor_key, vendor_data in vendors.items():
        if not isinstance(vendor_data, dict):
            continue
        models = vendor_data.get("models")
        if not isinstance(models, dict) or not models:
            continue

        provider_name = vendor_data.get("provider_name") or PROVIDER_NAMES.get(
            vendor_key,
            vendor_key.replace("_", " ").title(),
        )

        for model_name, model_data in models.items():
            if not _is_pricing_model(model_data):
                continue
            row: dict[str, Any] = {
                "vendor_key": vendor_key,
                "provider_name": provider_name,
                "model_name": model_name,
            }
            for field in PRICING_FIELDS:
                if field in model_data:
                    row[field] = model_data[field]
            rows.append(row)

    rows.sort(key=lambda item: (item["provider_name"], item["model_name"]))
    return rows


def build_api_response(pricing_path: Path | str = DEFAULT_PRICING_FILE) -> tuple[int, dict[str, Any]]:
    """Return (status_code, body). 200 + models[], or 500 + error on failure."""
    path = Path(pricing_path)
    try:
        if not path.exists():
            raise FileNotFoundError(f"Pricing file not found: {path}")

        with open(path, encoding="utf-8") as handle:
            pricing = json.load(handle)

        if not isinstance(pricing, dict):
            raise ValueError("Pricing data must be a JSON object")

        models = list_models(pricing)
        return 200, {
            "models": models,
            "count": len(models),
            "last_updated": pricing.get("last_updated"),
        }
    except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError, TypeError) as exc:
        return 500, {
            "error": "Failed to load pricing data",
            "detail": str(exc),
            "models": [],
            "count": 0,
        }
