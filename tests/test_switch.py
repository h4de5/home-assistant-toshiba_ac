"""Tests for the Toshiba AC switch platform."""
from unittest.mock import AsyncMock, MagicMock

import pytest
from toshiba_ac.device import ToshibaAcMeritA

from custom_components.toshiba_ac.switch import _SWITCH_DESCRIPTIONS

MERIT_A_SWITCHES = [d for d in _SWITCH_DESCRIPTIONS if d.ac_attr_name == "ac_merit_a"]

# Every switch paired with every merit A value other than its own.
OTHER_VALUE_CASES = [
    pytest.param(switch, value, id=f"{switch.key}-{value.name}")
    for switch in MERIT_A_SWITCHES
    for value in ToshibaAcMeritA
    if value != switch.ac_on_value
]


def create_mock_device(merit_a: ToshibaAcMeritA) -> MagicMock:
    """Create a device whose shared merit A attribute holds the given value."""
    device = MagicMock()
    device.name = "Test AC"
    device.ac_merit_a = merit_a
    device.set_ac_merit_a = AsyncMock()
    return device


@pytest.mark.asyncio
@pytest.mark.parametrize("switch", MERIT_A_SWITCHES, ids=lambda d: d.key)
async def test_turn_off_sends_off_when_switch_is_on(switch):
    """Turning off an active merit A switch sends OFF."""
    device = create_mock_device(switch.ac_on_value)

    await switch.async_turn_off(device)

    device.set_ac_merit_a.assert_awaited_once_with(ToshibaAcMeritA.OFF)


@pytest.mark.asyncio
@pytest.mark.parametrize(("switch", "merit_a"), OTHER_VALUE_CASES)
async def test_turn_off_keeps_other_merit_a_value(switch, merit_a):
    """Turning off an inactive switch must not overwrite another merit A value."""
    device = create_mock_device(merit_a)

    await switch.async_turn_off(device)

    device.set_ac_merit_a.assert_not_awaited()
