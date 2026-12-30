"""Shared Home Assistant stubs.

The integration imports Home Assistant at module load, but Home Assistant is
not installed in the test venv. All test modules therefore need the same stubs,
and they have to exist before the first import of the integration. pytest loads
this file first, so the stubs are installed here exactly once.
"""
import enum
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock


class ConfigEntryNotReady(Exception):
    """Stub for homeassistant.exceptions.ConfigEntryNotReady."""


class ConfigEntryAuthFailed(Exception):
    """Stub for homeassistant.exceptions.ConfigEntryAuthFailed."""


class ConfigEntryError(Exception):
    """Stub for homeassistant.exceptions.ConfigEntryError."""


class HomeAssistantError(Exception):
    """Stub for homeassistant.exceptions.HomeAssistantError."""


def _install() -> None:
    ha_mock = MagicMock()
    ha_mock.ConfigEntry = MagicMock
    ha_mock.HomeAssistant = MagicMock
    ha_mock.ServiceCall = MagicMock
    ha_mock.ConfigEntryNotReady = ConfigEntryNotReady
    ha_mock.ConfigEntryAuthFailed = ConfigEntryAuthFailed
    ha_mock.ConfigEntryError = ConfigEntryError
    ha_mock.HomeAssistantError = HomeAssistantError

    # persistent_notification.async_create and async_dismiss are @callback
    # functions, i.e. synchronous. The mocks must stay synchronous as well:
    # awaiting a MagicMock raises TypeError, exactly as in production. Using
    # AsyncMock here would hide that mistake.
    notification_mock = MagicMock()

    components_mock = MagicMock()
    components_mock.persistent_notification = notification_mock

    sys.modules["homeassistant"] = ha_mock
    sys.modules["homeassistant.config_entries"] = ha_mock
    sys.modules["homeassistant.core"] = ha_mock
    sys.modules["homeassistant.exceptions"] = ha_mock
    sys.modules["homeassistant.components"] = components_mock
    sys.modules["homeassistant.components.persistent_notification"] = notification_mock
    sys.modules["homeassistant.const"] = MagicMock()

    # climate platform tests need real base classes and enums: the entity
    # inherits from ClimateEntity, and the feature flags are OR-ed together.
    class ClimateEntity:  # noqa: D101
        pass

    class HVACMode(enum.StrEnum):  # noqa: D101
        AUTO = "auto"
        COOL = "cool"
        HEAT = "heat"
        DRY = "dry"
        FAN_ONLY = "fan_only"
        OFF = "off"

    class ClimateEntityFeature(enum.IntFlag):  # noqa: D101
        FAN_MODE = enum.auto()
        TARGET_TEMPERATURE = enum.auto()
        SWING_MODE = enum.auto()
        PRESET_MODE = enum.auto()
        TURN_ON = enum.auto()
        TURN_OFF = enum.auto()

    climate_mock = MagicMock()
    climate_mock.ClimateEntity = ClimateEntity
    climate_const = SimpleNamespace(
        FAN_OFF="off", ClimateEntityFeature=ClimateEntityFeature, HVACMode=HVACMode
    )
    sys.modules["homeassistant.components.climate"] = climate_mock
    sys.modules["homeassistant.components.climate.const"] = climate_const

    # entity.py inherits from helpers.entity.Entity and builds a DeviceInfo.
    class Entity:  # noqa: D101
        pass

    helpers_mock = MagicMock()
    entity_module = SimpleNamespace(Entity=Entity)
    registry_module = SimpleNamespace(DeviceInfo=MagicMock)
    sys.modules["homeassistant.helpers"] = helpers_mock
    sys.modules["homeassistant.helpers.entity"] = entity_module
    sys.modules["homeassistant.helpers.device_registry"] = registry_module


_install()


def persistent_notification_mock() -> MagicMock:
    """Return the stub used for homeassistant.components.persistent_notification."""
    return sys.modules["homeassistant.components.persistent_notification"]