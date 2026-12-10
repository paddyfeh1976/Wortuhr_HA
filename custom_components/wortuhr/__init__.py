import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .services import async_setup_services

_LOGGER = logging.getLogger(__name__)


@dataclass
class WortuhrRuntimeData:
    """Data available while a Wortuhr config entry is loaded."""

    coordinator: DataUpdateCoordinator[dict[str, Any]]


WortuhrConfigEntry = ConfigEntry[WortuhrRuntimeData]

PLATFORMS = [
    Platform.BUTTON,
    Platform.SELECT,
    Platform.TEXT,
    Platform.SWITCH,
    Platform.LIGHT,
    Platform.SENSOR,
    Platform.NOTIFY,
]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Wortuhr integration services."""
    await async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: WortuhrConfigEntry) -> bool:
    """Set up Wortuhr from a config entry."""
    host = entry.data[CONF_HOST]
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, 60)
    session = async_get_clientsession(hass)

    # Zentraler DataUpdateCoordinator
    async def async_get_api_data() -> dict[str, Any]:
        try:
            async with session.get(f"http://{host}/apidata", timeout=10) as response:
                if response.status != 200:
                    raise UpdateFailed(f"Fehler beim Abruf der API: {response.status}")
                return await response.json()
        except Exception as err:
            raise UpdateFailed(f"Kommunikationsfehler mit der Wortuhr: {err}")

    coordinator: DataUpdateCoordinator[dict[str, Any]] = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"Wortuhr {host} API",
        update_method=async_get_api_data,
        update_interval=timedelta(seconds=scan_interval),
    )

    # Ersten Abruf triggern
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = WortuhrRuntimeData(coordinator=coordinator)

    # Load button platform
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: WortuhrConfigEntry,
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
