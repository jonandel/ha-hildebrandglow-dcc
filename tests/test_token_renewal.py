"""Tests for renewing the Glowmarkt token."""

from types import SimpleNamespace

from custom_components.hildebrandglow_dcc import async_refresh_token
from homeassistant.core import HomeAssistant


async def test_token_renewal(hass: HomeAssistant):
    """The client signs in again; a failure keeps the old token."""
    client = SimpleNamespace(token="old", authenticate=lambda: "fresh")
    await async_refresh_token(hass, client)
    assert client.token == "fresh"

    def fail():
        raise RuntimeError("Authentication failed")

    client.authenticate = fail
    await async_refresh_token(hass, client)
    assert client.token == "fresh"
