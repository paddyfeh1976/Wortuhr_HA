"""Helper functions for the Wortuhr integration."""

from __future__ import annotations

from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


def async_get_entity_id_by_unique_id(
    hass: HomeAssistant, platform: str, unique_id: str
) -> str | None:
    """Sucht die echte aktuelle Entity-ID anhand der Unique-ID im Entity Registry."""
    registry = er.async_get(hass)
    return registry.async_get_entity_id(platform, DOMAIN, unique_id)


def build_device_info(host: str) -> DeviceInfo:
    """Create the shared Wortuhr device metadata."""
    return DeviceInfo(
        identifiers={(DOMAIN, host)},
        name="Wortuhr",
        manufacturer="Wortuhr",
        model="HTTP API",
        configuration_url=f"http://{host}",
    )


def restore_option(last_state: object | None, options: list[str]) -> str:
    """Restore a valid select option or fall back to the first option."""
    if last_state is not None:
        state = getattr(last_state, "state", None)
        if state in options:
            return state
    return options[0]


async def async_sync_linked_light(
    hass: HomeAssistant,
    light_unique_id: str,
    *,
    should_be_on: bool,
) -> bool:
    """Synchronize a linked light entity with a select or light state."""
    light_entity_id = async_get_entity_id_by_unique_id(
        hass,
        "light",
        light_unique_id,
    )
    if not light_entity_id:
        return False

    light_state = hass.states.get(light_entity_id)
    if light_state is None:
        return False

    desired_state = STATE_ON if should_be_on else STATE_OFF
    if light_state.state == desired_state:
        return False

    action = "turn_on" if should_be_on else "turn_off"
    await hass.services.async_call(
        "light",
        action,
        {"entity_id": light_entity_id},
        blocking=True,
    )
    return True
