"""Button to show the current message on the Wortuhr."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import COLOR_OPTIONS, DOMAIN, EVENT_ANIMATION_OPTIONS
from .entity import WortuhrEntity
from .helpers import build_device_info
from .services import async_show_event


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    host = config_entry.data.get(CONF_HOST)

    device_info = build_device_info(host)

    async_add_entities([WortuhrShowEventButton(hass, config_entry, device_info, host)])


class WortuhrShowEventButton(WortuhrEntity, ButtonEntity):
    _attr_translation_key = "show_event"
    _attr_icon = "mdi:calendar"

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
        self._attr_unique_id = f"wortuhr_show_event_{config_entry.entry_id}"

    async def async_press(self) -> None:
        # Resolve entity_ids from the entity registry using unique_id
        registry = er.async_get(self.hass)
        text_entity_id = registry.async_get_entity_id(
            "text",
            DOMAIN,
            f"wortuhr_message_text_{self.config_entry.entry_id}",
        )
        color_entity_id = registry.async_get_entity_id(
            "select",
            DOMAIN,
            f"wortuhr_message_color_select_{self.config_entry.entry_id}",
        )
        event_pre_animation_entity_id = registry.async_get_entity_id(
            "select",
            DOMAIN,
            f"wortuhr_pre_animation_select_{self.config_entry.entry_id}",
        )
        event_post_animation_entity_id = registry.async_get_entity_id(
            "select",
            DOMAIN,
            f"wortuhr_post_animation_select_{self.config_entry.entry_id}",
        )

        message_state = self.hass.states.get(text_entity_id) if text_entity_id else None
        color_state = self.hass.states.get(color_entity_id) if color_entity_id else None
        event_pre_animation_state = (
            self.hass.states.get(event_pre_animation_entity_id)
            if event_pre_animation_entity_id
            else None
        )
        event_post_animation_state = (
            self.hass.states.get(event_post_animation_entity_id)
            if event_post_animation_entity_id
            else None
        )

        text = message_state.state if message_state else ""
        color = COLOR_OPTIONS.get(color_state.state, 0) if color_state else 0
        event_pre_animation = (
            EVENT_ANIMATION_OPTIONS.get(event_pre_animation_state.state, "")
            if event_pre_animation_state
            else ""
        )
        event_post_animation = (
            EVENT_ANIMATION_OPTIONS.get(event_post_animation_state.state, "")
            if event_post_animation_state
            else ""
        )

        await async_show_event(
            self.hass,
            self._host,
            text,
            color,
            event_pre_animation,
            event_post_animation,
            0,
        )
