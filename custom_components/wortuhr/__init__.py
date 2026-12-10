from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .coordinator import WortuhrCoordinator
from .services import async_setup_services


@dataclass
class WortuhrRuntimeData:
    """Data available while a Wortuhr config entry is loaded."""

    coordinator: WortuhrCoordinator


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
    coordinator = WortuhrCoordinator(hass, session, host, scan_interval)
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
