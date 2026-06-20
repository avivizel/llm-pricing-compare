"""Tests for update_satisfaction.py and satisfaction_store merge helpers."""

import json
import pytest
from unittest.mock import Mock

from satisfaction_store import (
    merge_satisfaction,
    merge_satisfaction_results,
    save_satisfaction,
    load_satisfaction,
)
import update_satisfaction as update_mod


BASELINE = {
    "source": "llms 2.pdf",
    "vendor_defaults": {
        "github_copilot": {
            "summary": "67.9% AI-agent usage, 72% developer satisfaction",
            "usage_pct": 67.9,
            "satisfaction_pct": 72.0,
        },
        "claude": {
            "summary": "CSAT 3.80/5, NSS +11.1, NPS 54 (Claude Code 91% CSAT)",
            "csat_5": 3.8,
            "nss": 11.1,
            "nps": 54,
        },
    },
    "model_overrides": {
        "qwen": {
            "Qwen3.7 Max Preview": {
                "summary": "Arena rank #12, score 1526±18",
                "arena_rank": 12,
                "arena_score": 1526,
            }
        }
    },
}


@pytest.mark.unit
def test_merge_satisfaction_preserves_unfetched_vendors():
    fetched = {
        "source": "Stack Overflow 2025",
        "source_url": "https://survey.stackoverflow.co/2025/ai",
        "vendor_defaults": {
            "github_copilot": {
                "usage_pct": 68.0,
                "summary": "68% AI-agent usage (Stack Overflow survey)",
                "source": "Stack Overflow 2025",
            }
        },
    }
    merged = merge_satisfaction(BASELINE, fetched)

    assert merged["vendor_defaults"]["github_copilot"]["usage_pct"] == 68.0
    assert merged["vendor_defaults"]["github_copilot"]["satisfaction_pct"] == 72.0
    assert merged["vendor_defaults"]["claude"]["csat_5"] == 3.8


@pytest.mark.unit
def test_merge_satisfaction_results_tracks_sources():
    results = {
        "stackoverflow": (True, {
            "source": "Stack Overflow 2025",
            "source_url": "https://survey.stackoverflow.co/2025/ai",
            "vendor_defaults": {"tabnine": {"usage_pct": 5.0, "summary": "5% usage"}},
        }),
        "arena": (False, None),
    }
    merged = merge_satisfaction_results(BASELINE, results)

    assert merged["vendor_defaults"]["tabnine"]["usage_pct"] == 5.0
    assert merged["vendor_defaults"]["claude"]["csat_5"] == 3.8
    assert any("Stack Overflow" in s["name"] for s in merged["sources"])
    assert "updated" in merged


@pytest.mark.unit
def test_merge_satisfaction_results_no_success_keeps_baseline():
    results = {"stackoverflow": (False, None), "jetbrains": (False, None)}
    merged = merge_satisfaction_results(BASELINE, results)
    assert merged["vendor_defaults"]["claude"]["csat_5"] == 3.8
    assert "updated" not in merged


@pytest.mark.unit
def test_save_and_load_satisfaction(tmp_path):
    path = tmp_path / "satisfaction.json"
    save_satisfaction(BASELINE, path)
    loaded = load_satisfaction(path)
    assert loaded["vendor_defaults"]["claude"]["nps"] == 54


@pytest.mark.unit
def test_main_dry_run_no_write(tmp_path, monkeypatch, capsys):
    sat_file = tmp_path / "satisfaction.json"
    save_satisfaction(BASELINE, sat_file)

    monkeypatch.setattr(
        update_mod,
        "fetch_source",
        Mock(return_value=(True, {
            "source": "Test Source",
            "source_url": "https://example.com",
            "vendor_defaults": {"replit": {"usage_pct": 6.0, "summary": "6%"}},
        })),
    )
    monkeypatch.setattr(
        "sys.argv",
        ["update_satisfaction.py", "--dry-run", "-o", str(sat_file)],
    )

    with pytest.raises(SystemExit) as exc:
        update_mod.main()
    assert exc.value.code == 0

    reloaded = load_satisfaction(sat_file)
    assert reloaded["source"] == "llms 2.pdf"
    assert "Dry run" in capsys.readouterr().out


@pytest.mark.unit
def test_main_all_fail_exits_nonzero(tmp_path, monkeypatch):
    sat_file = tmp_path / "satisfaction.json"
    save_satisfaction(BASELINE, sat_file)

    monkeypatch.setattr(update_mod, "fetch_source", Mock(return_value=(False, None)))
    monkeypatch.setattr(
        "sys.argv",
        ["update_satisfaction.py", "-o", str(sat_file)],
    )

    with pytest.raises(SystemExit) as exc:
        update_mod.main()
    assert exc.value.code == 1

    reloaded = load_satisfaction(sat_file)
    assert reloaded["source"] == "llms 2.pdf"
