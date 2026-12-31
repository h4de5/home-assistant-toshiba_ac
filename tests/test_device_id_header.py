"""Tests for the Device-ID header that Toshiba's gateway expects."""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from custom_components.toshiba_ac import _create_device_manager


@pytest.mark.asyncio
async def test_requests_send_the_stored_device_id():
    """The header carries the device ID from the config entry."""
    entry = MagicMock()
    entry.data = {
        "username": "test@example.com",
        "password": "testpass",
        "device_id": "a1b2c3d4e5f60718",
        "sas_token": None,
    }
    login = {"access_token": "t", "token_type": "Bearer", "consumerId": "c"}
    response = MagicMock(status=200)
    response.json = AsyncMock(
        return_value={"IsSuccess": True, "ResObj": {**login, "SasToken": "sas"}}
    )

    with (
        patch("toshiba_ac.device_manager.ToshibaAcAmqpApi") as amqp_api,
        patch("toshiba_ac.utils.http_api.aiohttp.ClientSession") as session,
    ):
        amqp_api.return_value = MagicMock(connect=AsyncMock(), shutdown=AsyncMock())
        session.return_value.close = AsyncMock()
        session.return_value.post.return_value.__aenter__.return_value = response

        device_manager = _create_device_manager(entry)
        await device_manager.connect()
        await device_manager.shutdown()

    assert session.call_args.kwargs["headers"] == {"Device-ID": "a1b2c3d4e5f60718"}
    register = session.return_value.post.call_args
    assert register.kwargs["json"]["DeviceID"] == "test@example.com_a1b2c3d4e5f60718"
