"""DataUpdateCoordinator for Millhouse Data."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import MillhouseDataError, async_fetch_network_data, clamp_scan_interval
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class MillhouseDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator polling `/network-data.json` behind Cloudflare cache."""

    def __init__(self, hass: HomeAssistant, scan_interval_minutes: int) -> None:
        interval = clamp_scan_interval(scan_interval_minutes)
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=interval),
        )
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await async_fetch_network_data(self._session)
        except MillhouseDataError as err:
            raise UpdateFailed(str(err)) from err
