"""Tests for the Toshiba AC switch platform."""
from unittest.mock import AsyncMock, MagicMock

import pytest
from toshiba_ac.device import ToshibaAcMeritA

from custom_components.toshiba_ac.switch import _SWITCH_DESCRIPTIONS

MERIT_A_SWITCHES = [d for d in _SWITCH_DESCRIPTIONS if d.ac_attr_name == "ac_merit_a"]
NOT_ANOTHER_FEATURE = (ToshibaAcMeritA.OFF, ToshibaAcMeritA.NONE)

# Every switch paired with its own value, OFF, and the unknown value NONE.
SEND_OFF_CASES = [
    pytest.param(switch, value, id=f"{switch.key}-{value.name}")
    for switch in MERIT_A_SWITCHES
    for value in (switch.ac_on_value, *NOT_ANOTHER_FEATURE)
]

# Every switch paired with every merit A value that belongs to another feature.
OTHER_VALUE_CASES = [
    pytest.param(switch, value, id=f"{switch.key}-{value.name}")
    for switch in MERIT_A_SWITCHES
    for value in ToshibaAcMeritA
    if value != switch.ac_on_value and value not in NOT_ANOTHER_FEATURE
]


def create_mock_device(merit_a: ToshibaAcMeritA) -> MagicMock:
    """Create a device whose shared merit A attribute holds the given value."""
    device = MagicMock()
    device.name = "Test AC"
    device.ac_merit_a = merit_a
    device.set_ac_merit_a = AsyncMock()
    return device


@pytest.mark.asyncio
@pytest.mark.parametrize(("switch", "merit_a"), SEND_OFF_CASES)
async def test_turn_off_sends_off(switch, merit_a):
    """Turning off sends OFF unless another feature's value is known to be active.

    The integration may not have seen a change made with the remote yet, so OFF
    is sent even when it already believes the switch is off.
    """
    device = create_mock_device(merit_a)

    await switch.async_turn_off(device)

    device.set_ac_merit_a.assert_awaited_once_with(ToshibaAcMeritA.OFF)


@pytest.mark.asyncio
@pytest.mark.parametrize(("switch", "merit_a"), OTHER_VALUE_CASES)
async def test_turn_off_keeps_other_merit_a_value(switch, merit_a):
    """Turning off an inactive switch must not overwrite another merit A value."""
    device = create_mock_device(merit_a)

    await switch.async_turn_off(device)

    device.set_ac_merit_a.assert_not_awaited()
