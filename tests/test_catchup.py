"""Tests for how often the DCC catch-up is requested."""

from datetime import timedelta
from unittest.mock import patch

from custom_components.hildebrandglow_dcc import sensor
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util


class CountingResource:
    """A resource that counts catch-up requests."""

    classifier = "electricity.consumption"
    id = "res-1"

    def __init__(self):
        """Start counting."""
        self.catchups = 0

    def catchup(self):
        """Count a catch-up."""
        self.catchups += 1

    @staticmethod
    def get_readings(*_args, **_kwargs):
        """No readings."""
        return []


async def test_catchup_at_most_every_30_minutes(hass: HomeAssistant):
    """Readings can refresh every 15 minutes, but catch-up only every 30."""
    resource = CountingResource()
    coordinator = sensor.DataCoordinator(hass, resource, 15)
    start = dt_util.utcnow()
    for minutes in (0, 15, 30, 45, 60):
        with patch.object(
            sensor.dt_util, "utcnow", return_value=start + timedelta(minutes=minutes)
        ):
            await coordinator.async_refresh()
    assert resource.catchups == 3


async def test_catchup_every_poll_at_30_minutes(hass: HomeAssistant):
    """A 30 minute refresh that fires a moment early still catches up each time."""
    resource = CountingResource()
    coordinator = sensor.DataCoordinator(hass, resource, 30)
    start = dt_util.utcnow()
    for poll in range(5):
        # HA rounds the next refresh time down to the second, so each poll can
        # come up to a second short of 30 minutes after the last.
        when = start + poll * timedelta(minutes=30, seconds=-1)
        with patch.object(sensor.dt_util, "utcnow", return_value=when):
            await coordinator.async_refresh()
    assert resource.catchups == 5
