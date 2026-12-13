"""The Hildebrand Glow (DCC) integration."""

from __future__ import annotations

import logging

from glowmarkt import BrightClient
import requests

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import (
    CONF_DAILY_INTERVAL,
    CONF_TARIFF_INTERVAL,
    DOMAIN,
    MIN_DAILY_INTERVAL,
    MIN_TARIFF_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


def _interval(entry: ConfigEntry, key: str, default: int, minimum: int) -> int:
    """Return a refresh interval in minutes, raised to the minimum if needed."""
    value = int(entry.options.get(key, entry.data.get(key, default)))
    if value < minimum:
        # Saved before the minimum was raised: poll no faster than allowed.
        _LOGGER.warning(
            "%s of %s minutes is below the minimum of %s; using %s. "
            "Change it in the integration's options to remove this warning",
            key,
            value,
            minimum,
            minimum,
        )
        return minimum
    return value


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Hildebrand Glow (DCC) from a config entry."""
    _LOGGER.debug("Starting async_setup_entry for %s", DOMAIN)
    hass.data.setdefault(DOMAIN, {})
    # Authenticate with the API
    try:
        _LOGGER.debug("Authenticating with Glowmarkt API...")
        glowmarkt = await hass.async_add_executor_job(
            BrightClient, entry.data["username"], entry.data["password"]
        )
    except requests.exceptions.HTTPError as ex:
        _LOGGER.error(
            "HTTP error during API authentication: Status Code %s - %s",
            ex.response.status_code,
            ex,
        )
        raise ConfigEntryNotReady(f"HTTP Error: {ex.response.status_code}") from ex
    except requests.Timeout as ex:
        _LOGGER.error("Timeout during API authentication: %s", ex)
        raise ConfigEntryNotReady(f"Timeout: {ex}") from ex
    except requests.exceptions.ConnectionError as ex:
        _LOGGER.error("Connection error during API authentication: %s", ex)
        raise ConfigEntryNotReady(f"Cannot connect: {ex}") from ex
    except Exception as ex:  # pylint: disable=broad-except
        _LOGGER.exception("Unexpected exception during API authentication: %s", ex)
        raise ConfigEntryNotReady(f"Unexpected exception: {ex}") from ex
    else:
        _LOGGER.debug("Successful authentication. API object created.")

    # Set API object and config options, using options flow values if they exist
    hass.data[DOMAIN][entry.entry_id] = {
        "client": glowmarkt,
        CONF_DAILY_INTERVAL: _interval(
            entry, CONF_DAILY_INTERVAL, 15, MIN_DAILY_INTERVAL
        ),
        CONF_TARIFF_INTERVAL: _interval(
            entry, CONF_TARIFF_INTERVAL, 60, MIN_TARIFF_INTERVAL
        ),
    }
    _LOGGER.debug(
        "API object and config stored in hass.data. Forwarding setup to platforms..."
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    _LOGGER.debug("Finished async_setup_entry successfully.")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Starting async_unload_entry for %s", DOMAIN)
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
        _LOGGER.debug("Unload successful.")
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    await hass.config_entries.async_reload(entry.entry_id)
