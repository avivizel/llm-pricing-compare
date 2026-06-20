"""Unit tests for api_models.list_models and build_api_response."""

import json

import pytest

from api_models import build_api_response, list_models


SAMPLE_PRICING = {
    "last_updated": "2026-06-20T12:00:00+00:00",
    "vendors": {
        "claude": {
            "provider_name": "Anthropic",
            "models": {
                "Opus 4.8": {"base_input": 5.0, "output": 25.0},
                "Notes only": {"note": "not a pricing model"},
            },
        },
        "openai": {
            "models": {
                "GPT-5.5": {"base_input": 1.25, "output": 10.0},
            },
        },
        "empty_vendor": {
            "models": {},
        },
        "bad_vendor": "not-a-dict",
    },
}


@pytest.mark.unit
def test_list_models_flattens_vendors():
    rows = list_models(SAMPLE_PRICING)
    assert len(rows) == 2
    assert rows[0]["provider_name"] == "Anthropic"
    assert rows[0]["model_name"] == "Opus 4.8"
    assert rows[0]["base_input"] == 5.0
    assert rows[1]["model_name"] == "GPT-5.5"
    assert rows[1]["provider_name"] == "OpenAI"


@pytest.mark.unit
def test_list_models_skips_invalid_entries():
    pricing = {
        "vendors": {
            "claude": {
                "models": {
                    "Bad": "string-not-dict",
                    "Good": {"base_input": 1.0, "output": 2.0},
                }
            }
        }
    }
    rows = list_models(pricing)
    assert len(rows) == 1
    assert rows[0]["model_name"] == "Good"


@pytest.mark.unit
def test_list_models_empty_vendors():
    assert list_models({"vendors": {}}) == []
    assert list_models({}) == []
    assert list_models({"vendors": None}) == []


@pytest.mark.unit
def test_build_api_response_success(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    pricing_file.write_text(json.dumps(SAMPLE_PRICING), encoding="utf-8")

    status, body = build_api_response(pricing_file)

    assert status == 200
    assert body["count"] == len(body["models"]) == 2
    assert body["last_updated"] == "2026-06-20T12:00:00+00:00"
    assert body["models"][0]["vendor_key"] in {"claude", "openai"}


@pytest.mark.unit
def test_build_api_response_empty_database(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    pricing_file.write_text(json.dumps({"vendors": {}}), encoding="utf-8")

    status, body = build_api_response(pricing_file)

    assert status == 200
    assert body["models"] == []
    assert body["count"] == 0


@pytest.mark.unit
def test_build_api_response_missing_file(tmp_path):
    status, body = build_api_response(tmp_path / "missing.json")

    assert status == 500
    assert body["models"] == []
    assert body["count"] == 0
    assert "error" in body


@pytest.mark.unit
def test_build_api_response_invalid_json(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    pricing_file.write_text("{not valid json", encoding="utf-8")

    status, body = build_api_response(pricing_file)

    assert status == 500
    assert body["error"] == "Failed to load pricing data"
    assert body["models"] == []
