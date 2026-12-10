"""Select entity for Wortuhr event post-animation."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import EVENT_ANIMATION_OPTIONS
from .entity import WortuhrEntity
from .helpers import build_device_info


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    host = config_entry.data.get(CONF_HOST)

    device_info = build_device_info(host)

    async_add_entities(
        [WortuhrPostAnimationSelect(hass, config_entry, device_info, host)]
    )


class WortuhrPostAnimationSelect(WortuhrEntity, SelectEntity):
    _attr_translation_key = "event_post_animation"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(EVENT_ANIMATION_OPTIONS.keys())
    _attr_icon = "mdi:animation-play"

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        self.hass = hass
        self.config_entry = config_entry
        self._set_device_info(device_info)
        self._host = host
        self._attr_unique_id = f"wortuhr_post_animation_select_{config_entry.entry_id}"
        self._current = " "

    @property
    def current_option(self) -> str | None:
        return self._current

    async def async_select_option(self, option: str) -> None:
        if option not in EVENT_ANIMATION_OPTIONS:
            return
        self._current = option
        self.async_write_ha_state()
