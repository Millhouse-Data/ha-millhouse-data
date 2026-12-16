"""HTTP client and payload helpers for Millhouse Data (pure Python, no HA imports)."""

from __future__ import annotations

import asyncio
import html
from typing import Any

from .const import (
    DEFAULT_SCAN_INTERVAL_MINUTES,
    MAX_SCAN_INTERVAL_MINUTES,
    MAX_STATE_LENGTH,
    MIN_SCAN_INTERVAL_MINUTES,
    NETWORK_DATA_URL,
    REQUEST_TIMEOUT_SECONDS,
    USER_AGENT,
)


class MillhouseDataError(Exception):
    """Raised when the Millhouse Data network feed cannot be fetched or parsed."""


def clamp_scan_interval(minutes: int | float | None) -> int:
    """Clamp polling interval into the supported [30, 60] minute range."""
    if minutes is None:
        return DEFAULT_SCAN_INTERVAL_MINUTES
    try:
        value = int(round(float(minutes)))
    except (TypeError, ValueError):
        return DEFAULT_SCAN_INTERVAL_MINUTES
    return max(MIN_SCAN_INTERVAL_MINUTES, min(MAX_SCAN_INTERVAL_MINUTES, value))


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return html.unescape(str(value)).strip()


def _parse_int_or_none(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_network_payload(payload: Any) -> dict[str, Any]:
    """Validate and normalize the `/network-data.json` response."""
    if not isinstance(payload, dict):
        raise MillhouseDataError("Invalid network payload: expected JSON object")

    raw_trackers = payload.get("trackers")
    if not isinstance(raw_trackers, list):
        raise MillhouseDataError("Invalid network payload: missing 'trackers' list")

    trackers: dict[str, dict[str, Any]] = {}
    for item in raw_trackers:
        if not isinstance(item, dict):
            continue
        slug = item.get("slug")
        if not isinstance(slug, str) or not slug.strip():
            continue
        slug = slug.strip()

        name = _clean_text(item.get("name")) or slug
        motto = _clean_text(item.get("motto"))
        latest_reading = _clean_text(item.get("latest_reading"))
        details_url = str(item.get("url") or "").strip()
        country = str(item.get("country") or "XX").strip().upper() or "XX"
        language = str(item.get("language") or "en").strip().lower() or "en"
        hub = str(item.get("hub") or "").strip()
        update_frequency = str(item.get("update_frequency") or "").strip()
        source_status = str(item.get("source_status") or "unknown").strip().lower() or "unknown"
        last_good_date = item.get("last_good_date")
        if last_good_date is not None:
            last_good_date = str(last_good_date).strip() or None

        trackers[slug] = {
            "slug": slug,
            "name": name,
            "motto": motto,
            "details_url": details_url,
            "country": country,
            "language": language,
            "hub": hub,
            "update_frequency": update_frequency,
            "pages": _parse_int_or_none(item.get("pages")),
            "latest_reading": latest_reading,
            "source_status": source_status,
            "last_good_date": last_good_date,
            "alert_count": _parse_int_or_none(item.get("alert_count")),
        }

    return {
        "network": _clean_text(payload.get("network")) or "Millhouse Data",
        "updated_utc": str(payload.get("updated_utc") or "").strip() or None,
        "counts": payload.get("counts") if isinstance(payload.get("counts"), dict) else {},
        "trackers": trackers,
    }


def format_tracker_state(tracker: dict[str, Any]) -> str:
    """Build a Home Assistant sensor state string <= 255 chars."""
    latest = _clean_text(tracker.get("latest_reading"))
    if latest:
        state = latest
    else:
        alert_count = _parse_int_or_none(tracker.get("alert_count"))
        if alert_count is not None:
            state = f"{alert_count} active"
        else:
            status = str(tracker.get("source_status") or "").strip()
            state = status if status else "unknown"

    if len(state) > MAX_STATE_LENGTH:
        return state[: MAX_STATE_LENGTH - 1].rstrip() + "…"
    return state


def build_tracker_options(trackers: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    """Build sorted SelectSelector options `[{'value': slug, 'label': '[CC] Name'}, ...]`."""
    ordered = sorted(
        trackers.values(),
        key=lambda item: (
            item.get("country", "XX") == "XX",
            item.get("country", "XX"),
            str(item.get("name", "")).lower(),
        ),
    )
    options: list[dict[str, str]] = []
    for item in ordered:
        country = item.get("country", "XX")
        country_label = "WORLD" if country == "XX" else country
        options.append(
            {
                "value": item["slug"],
                "label": f"[{country_label}] {item['name']}",
            }
        )
    return options


async def async_fetch_network_data(
    session: Any,
    url: str = NETWORK_DATA_URL,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Fetch and parse `/network-data.json` with an explicit User-Agent header."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    try:
        async with asyncio.timeout(timeout):
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    raise MillhouseDataError(f"Unexpected HTTP status {response.status} from {url}")
                payload = await response.json(content_type=None)
    except MillhouseDataError:
        raise
    except (TimeoutError, asyncio.TimeoutError) as err:
        raise MillhouseDataError(f"Timeout fetching {url}") from err
    except Exception as err:
        raise MillhouseDataError(f"Failed to fetch {url}: {err}") from err

    return parse_network_payload(payload)
