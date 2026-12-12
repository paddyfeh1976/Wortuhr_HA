from dataclasses import dataclass
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN
from .coordinator import WortuhrCoordinator
from .services import async_setup_services

_CARD_URL = f"/{DOMAIN}/{DOMAIN}-message-card.js"
_CARD_PATH = Path(__file__).parent / "www" / f"{DOMAIN}-message-card.js"
_CARD_REGISTERED = f"{DOMAIN}_frontend_card_registered"


async def _async_register_frontend_card(hass: HomeAssistant) -> None:
    """Register the Lovelace card for supported Home Assistant HTTP APIs."""
    if hass.data.get(_CARD_REGISTERED):
        return

    from homeassistant.components.frontend import add_extra_js_url

    if hasattr(hass.http, "async_register_static_paths"):
        from homeassistant.components.http import StaticPathConfig

        await hass.http.async_register_static_paths(
            [StaticPathConfig(_CARD_URL, str(_CARD_PATH), cache_headers=False)]
        )
    else:
        hass.http.register_static_path(_CARD_URL, str(_CARD_PATH), False)

    add_extra_js_url(hass, _CARD_URL)
    hass.data[_CARD_REGISTERED] = True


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
    await _async_register_frontend_card(hass)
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
