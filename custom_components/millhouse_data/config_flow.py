"""Config flow and options flow for Millhouse Data."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import (
    MillhouseDataError,
    async_fetch_network_data,
    build_tracker_options,
    clamp_scan_interval,
)
from .const import (
    CONF_SCAN_INTERVAL,
    CONF_TRACKERS,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
    MAX_SCAN_INTERVAL_MINUTES,
    MIN_SCAN_INTERVAL_MINUTES,
)


def _build_schema(
    options: list[dict[str, str]],
    default_trackers: list[str],
    default_interval: int,
) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_TRACKERS, default=default_trackers): SelectSelector(
                SelectSelectorConfig(
                    options=options,
                    multiple=True,
                    mode=SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(CONF_SCAN_INTERVAL, default=default_interval): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL_MINUTES,
                    max=MAX_SCAN_INTERVAL_MINUTES,
                    step=5,
                    unit_of_measurement="min",
                    mode=NumberSelectorMode.SLIDER,
                )
            ),
        }
    )


class MillhouseDataConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Millhouse Data."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> MillhouseDataOptionsFlow:
        return MillhouseDataOptionsFlow(config_entry)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        errors: dict[str, str] = {}
        options: list[dict[str, str]] = []

        session = async_get_clientsession(self.hass)
        try:
            payload = await async_fetch_network_data(session)
            options = build_tracker_options(payload["trackers"])
        except MillhouseDataError:
            errors["base"] = "cannot_connect"

        if user_input is not None and not errors:
            selected = [str(s) for s in user_input.get(CONF_TRACKERS, []) if str(s).strip()]
            if not selected:
                errors[CONF_TRACKERS] = "no_trackers_selected"
            else:
                return self.async_create_entry(
                    title="Millhouse Data",
                    data={
                        CONF_TRACKERS: selected,
                        CONF_SCAN_INTERVAL: clamp_scan_interval(user_input.get(CONF_SCAN_INTERVAL)),
                    },
                )

        default_trackers = (
            list(user_input.get(CONF_TRACKERS, []))
            if user_input is not None
            else []
        )
        default_interval = (
            clamp_scan_interval(user_input.get(CONF_SCAN_INTERVAL))
            if user_input is not None
            else DEFAULT_SCAN_INTERVAL_MINUTES
        )

        return self.async_show_form(
            step_id="user",
            data_schema=_build_schema(options, default_trackers, default_interval),
            errors=errors,
        )


class MillhouseDataOptionsFlow(OptionsFlow):
    """Handle options flow to update selected observatories and polling interval."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage selected trackers and scan interval."""
        errors: dict[str, str] = {}
        options: list[dict[str, str]] = []

        session = async_get_clientsession(self.hass)
        try:
            payload = await async_fetch_network_data(session)
            options = build_tracker_options(payload["trackers"])
        except MillhouseDataError:
            errors["base"] = "cannot_connect"

        current_trackers = list(
            self._config_entry.options.get(
                CONF_TRACKERS,
                self._config_entry.data.get(CONF_TRACKERS, []),
            )
        )
        current_interval = clamp_scan_interval(
            self._config_entry.options.get(
                CONF_SCAN_INTERVAL,
                self._config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL_MINUTES),
            )
        )

        if not options and current_trackers:
            options = [{"value": slug, "label": slug} for slug in current_trackers]

        if user_input is not None and not errors:
            selected = [str(s) for s in user_input.get(CONF_TRACKERS, []) if str(s).strip()]
            if not selected:
                errors[CONF_TRACKERS] = "no_trackers_selected"
            else:
                return self.async_create_entry(
                    title="",
                    data={
                        CONF_TRACKERS: selected,
                        CONF_SCAN_INTERVAL: clamp_scan_interval(user_input.get(CONF_SCAN_INTERVAL)),
                    },
                )

        default_trackers = (
            list(user_input.get(CONF_TRACKERS, []))
            if user_input is not None
            else current_trackers
        )
        default_interval = (
            clamp_scan_interval(user_input.get(CONF_SCAN_INTERVAL))
            if user_input is not None
            else current_interval
        )

        return self.async_show_form(
            step_id="init",
            data_schema=_build_schema(options, default_trackers, default_interval),
            errors=errors,
        )
