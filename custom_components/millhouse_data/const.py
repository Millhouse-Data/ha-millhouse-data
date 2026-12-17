"""Constants for the Millhouse Data integration."""

from __future__ import annotations

DOMAIN = "millhouse_data"

NETWORK_DATA_URL = "https://millhousedata.com/network-data.json"
API_STATUS_URL = "https://millhousedata.com/api-status/"
ATTRIBUTION = "Data provided by Millhouse Data (https://millhousedata.com/)"
USER_AGENT = "ha-millhouse-data/1.0.0 (+https://github.com/Millhouse-Data/ha-millhouse-data)"

CONF_TRACKERS = "trackers"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL_MINUTES = 45
MIN_SCAN_INTERVAL_MINUTES = 30
MAX_SCAN_INTERVAL_MINUTES = 60

REQUEST_TIMEOUT_SECONDS = 20
MAX_STATE_LENGTH = 255

DEFAULT_ICON = "mdi:database-eye"
HUB_ICONS: dict[str, str] = {
    "energy-fuel": "mdi:gas-station",
    "schools-colleges": "mdi:school",
    "flights-trains-strikes": "mdi:train-car",
    "weather-earthquakes": "mdi:weather-lightning-rainy",
    "recalls-safety": "mdi:shield-alert",
    "housing-money": "mdi:home-city",
    "space-sky": "mdi:rocket-launch",
}
