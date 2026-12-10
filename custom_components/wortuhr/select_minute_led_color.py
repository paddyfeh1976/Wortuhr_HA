"""Select entity for Wortuhr message color."""

from __future__ import annotations

from typing import ClassVar

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import COLOR_OPTIONS
from .entity import WortuhrEntity
from .helpers import build_device_info, restore_option
from .services import async_set_setting


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    host = config_entry.data.get(CONF_HOST)

    device_info = build_device_info(host)

    async_add_entities(
        [WortuhrMinuteLedColorSelect(hass, config_entry, device_info, host)]
    )


class WortuhrMinuteLedColorSelect(WortuhrEntity, SelectEntity, RestoreEntity):
    _attr_translation_key = "minute_led_color"
    _attr_options: ClassVar[list[str]] = list(COLOR_OPTIONS.keys())
    _attr_icon = "mdi:led-strip"
    _attr_entity_category = EntityCategory.CONFIG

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
        self._attr_unique_id = (
            f"wortuhr_minute_led_color_select_{config_entry.entry_id}"
        )

    async def async_added_to_hass(self) -> None:
        """Wird aufgerufen, wenn die Entität zu Home Assistant hinzugefügt wurde."""
        # Wichtig: Immer die Basisklassen-Methode aufrufen
        await super().async_added_to_hass()

        # 1. Letzten Status wiederherstellen (falls verfügbar)
        last_state = await self.async_get_last_state()
        self._current_option = restore_option(last_state, self._attr_options)

    @property
    def current_option(self) -> str | None:
        return self._current_option

    async def async_select_option(self, option: str) -> None:
        if option not in COLOR_OPTIONS:
            return

        await async_set_setting(
            self.hass,
            self._host,
            "cco",
            COLOR_OPTIONS[option],
        )
        self._current_option = option
        self.async_write_ha_state()
