"""Tests for pricing_store helpers."""

import pytest

from pricing_store import PROVIDER_NAMES, ensure_provider_names


@pytest.mark.unit
def test_ensure_provider_names_adds_missing_fields():
    data = {
        "vendors": {
            "claude": {"models": {"Opus 4.8": {"base_input": 5.0, "output": 25.0}}},
            "ibm_granite": {"models": {"Granite 4-H Small": {"base_input": 0.06, "output": 0.26}}},
        }
    }

    result = ensure_provider_names(data)

    assert result["vendors"]["claude"]["provider_name"] == "Anthropic"
    assert result["vendors"]["ibm_granite"]["provider_name"] == "IBM"


@pytest.mark.unit
def test_provider_names_never_match_model_names():
    model_names = {
        "Opus 4.8",
        "GPT-5.5",
        "Gemini 3.5 Flash",
        "Granite 4-H Small",
        "DeepSeek V4 Flash",
    }
    provider_labels = set(PROVIDER_NAMES.values())
    overlap = provider_labels.intersection(model_names)
    assert not overlap
