"""Tests for satisfaction_store."""

import pytest

from pricing_store import load_pricing, save_pricing
from satisfaction_store import apply_satisfaction, load_satisfaction, satisfaction_for_model


@pytest.mark.unit
def test_satisfaction_for_model_uses_vendor_default():
    data = load_satisfaction()
    entry = satisfaction_for_model("claude", "Opus 4.8", data)
    assert entry is not None
    assert entry["summary"] == "CSAT 3.80/5, NSS +11.1, NPS 54 (Claude Code 91% CSAT)"
    assert entry["csat_5"] == 3.8


@pytest.mark.unit
def test_satisfaction_for_model_uses_override():
    data = load_satisfaction()
    entry = satisfaction_for_model("qwen", "Qwen3.7 Max Preview", data)
    assert "Arena rank #12" in entry["summary"]


@pytest.mark.unit
def test_apply_satisfaction_adds_model_fields():
    pricing = {
        "vendors": {
            "claude": {
                "models": {
                    "Sonnet 4.6": {"base_input": 3.0, "output": 15.0},
                }
            }
        }
    }
    result = apply_satisfaction(pricing)
    model = result["vendors"]["claude"]["models"]["Sonnet 4.6"]
    assert "satisfaction" in model
    assert model["satisfaction"]["csat_5"] == 3.8


@pytest.mark.unit
def test_save_pricing_includes_satisfaction(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    sample = {
        "vendors": {
            "deepseek": {
                "models": {
                    "DeepSeek V4 Flash": {"base_input": 0.14, "output": 0.28}
                }
            }
        }
    }
    save_pricing(sample, pricing_file, verbose=False)
    saved = load_pricing(pricing_file)
    model = saved["vendors"]["deepseek"]["models"]["DeepSeek V4 Flash"]
    assert model["satisfaction"]["nss"] == 12.5
