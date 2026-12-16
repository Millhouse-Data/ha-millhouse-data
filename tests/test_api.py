"""Unit tests for Millhouse Data pure-Python API helpers."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import types

COMPONENT_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "millhouse_data"


def _load_api_modules():
    pkg = types.ModuleType("millhouse_data_pkg")
    pkg.__path__ = [str(COMPONENT_DIR)]
    sys.modules["millhouse_data_pkg"] = pkg

    const_spec = importlib.util.spec_from_file_location(
        "millhouse_data_pkg.const", COMPONENT_DIR / "const.py"
    )
    const_mod = importlib.util.module_from_spec(const_spec)
    sys.modules["millhouse_data_pkg.const"] = const_mod
    assert const_spec and const_spec.loader
    const_spec.loader.exec_module(const_mod)

    api_spec = importlib.util.spec_from_file_location(
        "millhouse_data_pkg.api", COMPONENT_DIR / "api.py"
    )
    api_mod = importlib.util.module_from_spec(api_spec)
    sys.modules["millhouse_data_pkg.api"] = api_mod
    assert api_spec and api_spec.loader
    api_spec.loader.exec_module(api_mod)
    return const_mod, api_mod


def test_parse_and_format_tracker():
    _, api = _load_api_modules()
    payload = {
        "network": "Millhouse Data",
        "updated_utc": "2026-12-16T13:50:00Z",
        "counts": {"trackers": 2},
        "trackers": [
            {
                "slug": "earthquakes",
                "name": "Earthquakes &amp; Quakes",
                "motto": "Global M4.5+",
                "url": "https://millhousedata.com/earthquakes/",
                "country": "XX",
                "language": "en",
                "hub": "weather-earthquakes",
                "update_frequency": "hourly",
                "pages": 494,
                "latest_reading": "21 quakes &amp; M5.7",
                "source_status": "operational",
                "last_good_date": "2026-12-16",
                "alert_count": 21,
            },
            {
                "slug": "uk-floods",
                "name": "UK Floods",
                "url": "https://millhousedata.com/uk-floods/",
                "country": "GB",
                "hub": "weather-earthquakes",
                "source_status": "operational",
                "latest_reading": "",
                "alert_count": 5,
            },
        ],
    }

    parsed = api.parse_network_payload(payload)
    assert set(parsed["trackers"].keys()) == {"earthquakes", "uk-floods"}
    eq = parsed["trackers"]["earthquakes"]
    assert eq["name"] == "Earthquakes & Quakes"
    assert eq["details_url"] == "https://millhousedata.com/earthquakes/"
    assert api.format_tracker_state(eq) == "21 quakes & M5.7"
    assert api.format_tracker_state(parsed["trackers"]["uk-floods"]) == "5 active"

    options = api.build_tracker_options(parsed["trackers"])
    assert [opt["value"] for opt in options] == ["uk-floods", "earthquakes"]
    assert options[0]["label"] == "[GB] UK Floods"
    assert options[1]["label"] == "[WORLD] Earthquakes & Quakes"


def test_clamp_scan_interval_and_truncation():
    const, api = _load_api_modules()
    assert api.clamp_scan_interval(None) == const.DEFAULT_SCAN_INTERVAL_MINUTES
    assert api.clamp_scan_interval(5) == const.MIN_SCAN_INTERVAL_MINUTES
    assert api.clamp_scan_interval(120) == const.MAX_SCAN_INTERVAL_MINUTES
    assert api.clamp_scan_interval(45) == 45

    long_text = "x" * 300
    state = api.format_tracker_state({"latest_reading": long_text})
    assert len(state) == const.MAX_STATE_LENGTH
    assert state.endswith("…")
