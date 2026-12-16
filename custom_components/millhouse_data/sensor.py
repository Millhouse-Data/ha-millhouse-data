"""Sensor platform for Millhouse Data."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import format_tracker_state
from .const import (
    API_STATUS_URL,
    ATTRIBUTION,
    CONF_TRACKERS,
    DEFAULT_ICON,
    DOMAIN,
    HUB_ICONS,
)
from .coordinator import MillhouseDataCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Millhouse Data sensors from a config entry."""
    coordinator: MillhouseDataCoordinator = hass.data[DOMAIN][entry.entry_id]
    selected_slugs = entry.options.get(CONF_TRACKERS, entry.data.get(CONF_TRACKERS, []))

    entities = [
        MillhouseTrackerSensor(coordinator, entry.entry_id, str(slug))
        for slug in selected_slugs
        if str(slug).strip()
    ]
    async_add_entities(entities)


class MillhouseTrackerSensor(CoordinatorEntity[MillhouseDataCoordinator], SensorEntity):
    """Representation of a Millhouse Data observatory sensor."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self,
        coordinator: MillhouseDataCoordinator,
        entry_id: str,
        slug: str,
    ) -> None:
        super().__init__(coordinator)
        self._slug = slug
        self._attr_unique_id = f"{DOMAIN}_{slug}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Millhouse Data",
            manufacturer="Millhouse Data",
            model="Public Data Observatories",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=API_STATUS_URL,
        )

    @property
    def _tracker(self) -> dict[str, Any] | None:
        data = self.coordinator.data or {}
        trackers = data.get("trackers") or {}
        item = trackers.get(self._slug)
        return item if isinstance(item, dict) else None

    @property
    def available(self) -> bool:
        """Return True if coordinator succeeded and tracker exists in payload."""
        return super().available and self._tracker is not None

    @property
    def name(self) -> str:
        """Return the observatory display name."""
        tracker = self._tracker
        if tracker and tracker.get("name"):
            return str(tracker["name"])
        return self._slug

    @property
    def icon(self) -> str:
        """Return an MDI icon matching the observatory hub."""
        tracker = self._tracker
        if tracker:
            return HUB_ICONS.get(str(tracker.get("hub") or ""), DEFAULT_ICON)
        return DEFAULT_ICON

    @property
    def native_value(self) -> str | None:
        """Return the synthetic status or latest reading (<= 255 chars)."""
        tracker = self._tracker
        if tracker is None:
            return None
        return format_tracker_state(tracker)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return observatory metadata and `details_url` linking to the site."""
        tracker = self._tracker
        if tracker is None:
            return {"slug": self._slug}
        network_updated_utc = (self.coordinator.data or {}).get("updated_utc")
        return {
            "details_url": tracker.get("details_url", ""),
            "slug": tracker.get("slug", self._slug),
            "country": tracker.get("country", ""),
            "hub": tracker.get("hub", ""),
            "source_status": tracker.get("source_status", ""),
            "latest_reading": tracker.get("latest_reading", ""),
            "alert_count": tracker.get("alert_count"),
            "last_good_date": tracker.get("last_good_date"),
            "update_frequency": tracker.get("update_frequency", ""),
            "pages": tracker.get("pages"),
            "network_updated_utc": network_updated_utc,
        }
