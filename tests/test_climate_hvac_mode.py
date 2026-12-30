"""Regression tests for ToshibaClimate.hvac_mode with toshiba-ac 0.3.14.

Since 0.3.14, unknown state codes parse as ToshibaAcMode.NONE instead of
raising KeyError. hvac_mode must report no mode for it, not crash.
"""
from types import SimpleNamespace

from toshiba_ac.device import ToshibaAcMode, ToshibaAcStatus

from custom_components.toshiba_ac.climate import ToshibaClimate
from homeassistant.components.climate.const import HVACMode


def _climate(ac_mode):
    device = SimpleNamespace(
        ac_unique_id="test-unit",
        device_id="device-id",
        name="Test unit",
        firmware_version="1.0",
        ac_status=ToshibaAcStatus.ON,
        ac_mode=ac_mode,
        supported=SimpleNamespace(ac_fan_mode=[], ac_swing_mode=[]),
    )
    return ToshibaClimate(device)


def test_hvac_mode_unknown_code_reports_none():
    assert _climate(ToshibaAcMode.NONE).hvac_mode is None


def test_hvac_mode_known_code_maps_to_hvac_mode():
    assert _climate(ToshibaAcMode.COOL).hvac_mode is HVACMode.COOL
