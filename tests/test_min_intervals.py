"""Tests for the minimum refresh intervals."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hildebrandglow_dcc import _interval
from custom_components.hildebrandglow_dcc.const import (
    CONF_DAILY_INTERVAL,
    CONF_TARIFF_INTERVAL,
    DOMAIN,
)
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


def _entry(options):
    return MockConfigEntry(
        domain=DOMAIN,
        data={"username": "user@example.com", "password": "secret"},
        options=options,
    )


@pytest.mark.usefixtures("enable_custom_integrations")
@pytest.mark.parametrize(
    ("daily", "tariff", "errors"),
    [
        (15, 30, None),
        (14, 30, {CONF_DAILY_INTERVAL: "daily_interval_too_short"}),
        (15, 29, {CONF_TARIFF_INTERVAL: "tariff_interval_too_short"}),
        (
            5,
            5,
            {
                CONF_DAILY_INTERVAL: "daily_interval_too_short",
                CONF_TARIFF_INTERVAL: "tariff_interval_too_short",
            },
        ),
    ],
)
async def test_options_minimums(hass: HomeAssistant, daily, tariff, errors):
    """The options form rejects intervals below the minimums, per field."""
    entry = _entry({CONF_DAILY_INTERVAL: 30, CONF_TARIFF_INTERVAL: 60})
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_DAILY_INTERVAL: daily, CONF_TARIFF_INTERVAL: tariff},
    )
    if errors is None:
        assert result["type"] is FlowResultType.CREATE_ENTRY
    else:
        assert result["type"] is FlowResultType.FORM
        assert result["errors"] == errors


def test_saved_interval_raised_to_minimum(caplog):
    """An interval saved below the minimum is raised, with a warning."""
    entry = _entry({CONF_DAILY_INTERVAL: 5})
    assert _interval(entry, CONF_DAILY_INTERVAL, 15, 15) == 15
    assert "below the minimum" in caplog.text


def test_saved_interval_kept():
    """Intervals at or above the minimum, or unset, are used as they are."""
    assert (
        _interval(_entry({CONF_DAILY_INTERVAL: 45}), CONF_DAILY_INTERVAL, 15, 15) == 45
    )
    assert _interval(_entry({}), CONF_TARIFF_INTERVAL, 60, 30) == 60
