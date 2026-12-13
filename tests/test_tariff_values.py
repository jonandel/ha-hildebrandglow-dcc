"""Tests for tariffs that arrive without a rate or standing charge."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from custom_components.hildebrandglow_dcc import sensor


def _tariff(rate=None, standing_charge=None):
    rates = SimpleNamespace()
    if rate is not None:
        rates.rate = SimpleNamespace(value=rate)
    if standing_charge is not None:
        rates.standing_charge = SimpleNamespace(value=standing_charge)
    return SimpleNamespace(current_rates=rates)


def test_tariff_value_in_pounds():
    """Pence from Glowmarkt become pounds."""
    tariff = _tariff(rate="24.5", standing_charge=60)
    assert sensor.tariff_value(tariff, "rate") == pytest.approx(0.245)
    assert sensor.tariff_value(tariff, "standing_charge") == pytest.approx(0.60)


@pytest.mark.parametrize(
    "tariff",
    [
        _tariff(),
        _tariff(rate=""),
        _tariff(rate=None, standing_charge=60),
        SimpleNamespace(current_rates=None),
        SimpleNamespace(),
    ],
)
def test_missing_rate_is_none(tariff):
    """A missing or empty rate is None instead of an exception."""
    assert sensor.tariff_value(tariff, "rate") is None


@pytest.mark.parametrize(
    ("cls", "tariff", "expected"),
    [
        (sensor.Rate, _tariff(rate="24.5"), 0.245),
        (sensor.Rate, _tariff(standing_charge=60), None),
        (sensor.Standing, _tariff(standing_charge=60), 0.6),
        (sensor.Standing, _tariff(rate="24.5"), None),
    ],
)
def test_sensor_unavailable_without_value(cls, tariff, expected):
    """The sensor shows the value, or goes unavailable without crashing."""
    coordinator = MagicMock(data=tariff, last_update_success=True)
    resource = SimpleNamespace(id="res-1", classifier="electricity.consumption")
    entity = cls(coordinator, resource, SimpleNamespace(name=None))
    entity.async_write_ha_state = MagicMock()
    # pylint: disable-next=protected-access
    entity._handle_coordinator_update()  # skipcq: PYL-W0212
    assert entity.native_value == expected
    assert entity.available is (expected is not None)
