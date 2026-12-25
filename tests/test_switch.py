"""Tests for the Toshiba AC switch platform."""
from unittest.mock import AsyncMock, MagicMock

import pytest
from toshiba_ac.device import ToshibaAcMeritA

from custom_components.toshiba_ac.switch import _SWITCH_DESCRIPTIONS

ECO = next(d for d in _SWITCH_DESCRIPTIONS if d.key == "eco_mode")


def create_mock_device(merit_a: ToshibaAcMeritA) -> MagicMock:
    """Create a device whose shared merit A attribute holds the given value."""
    device = MagicMock()
    device.name = "Test AC"
    device.ac_merit_a = merit_a
    device.set_ac_merit_a = AsyncMock()
    return device


@pytest.mark.asyncio
async def test_turn_off_sends_off_when_switch_is_on():
    """Turning off an active merit A switch sends OFF."""
    device = create_mock_device(ToshibaAcMeritA.ECO)

    await ECO.async_turn_off(device)

    device.set_ac_merit_a.assert_awaited_once_with(ToshibaAcMeritA.OFF)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "merit_a", [ToshibaAcMeritA.HIGH_POWER, ToshibaAcMeritA.OFF]
)
async def test_turn_off_keeps_other_merit_a_feature(merit_a):
    """Turning off an inactive switch must not clear another merit A feature."""
    device = create_mock_device(merit_a)

    await ECO.async_turn_off(device)

    device.set_ac_merit_a.assert_not_awaited()
