"""Light entity for Wortuhr background color control."""

from __future__ import annotations

from typing import Any, ClassVar

from homeassistant.components.light import ATTR_RGB_COLOR, ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util.color import color_rgb_to_hex

from .entity import WortuhrEntity
from .helpers import async_get_entity_id_by_unique_id, build_device_info
from .services import async_set_background_color

DEFAULT_BACKGROUND_RGB = (26, 0, 188)


def normalize_rgb_color(value: Any) -> tuple[int, int, int] | None:
    """Validate and normalize an RGB value from Home Assistant."""
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        return None
    if any(
        isinstance(channel, bool) or not isinstance(channel, int) for channel in value
    ):
        return None
    if any(channel < 0 or channel > 255 for channel in value):
        return None
    return tuple(value)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    host = config_entry.data.get(CONF_HOST)
    device_info = build_device_info(host)
    async_add_entities([WortuhrBackgroundLight(hass, config_entry, device_info, host)])


class WortuhrBackgroundLight(WortuhrEntity, LightEntity, RestoreEntity):
    _attr_translation_key = "background_light"
    _attr_icon = "mdi:led-strip"

    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes: ClassVar[set[ColorMode]] = {ColorMode.RGB}

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        self.hass = hass
        self._host = host
        self._set_device_info(device_info)
        self._entry_id = config_entry.entry_id
        self._attr_unique_id = f"wortuhr_background_light_{self._entry_id}"
        self._is_on = True
        self._rgb_color = DEFAULT_BACKGROUND_RGB

        # Ziel-Verknüpfung zum Background-Option Select
        self._target_select_unique_id = f"wortuhr_background_option_{self._entry_id}"

    async def async_added_to_hass(self) -> None:
        """Wird aufgerufen, wenn die Entität zu Home Assistant hinzugefügt wurde."""
        # Wichtig: Immer die Basisklassen-Methode aufrufen
        await super().async_added_to_hass()

        # 1. Letzten Status wiederherstellen (falls verfügbar)
        last_state = await self.async_get_last_state()
        if last_state is not None:
            self._is_on = last_state.state == STATE_ON

            rgb_value = last_state.attributes.get(ATTR_RGB_COLOR)
            normalized_rgb = normalize_rgb_color(rgb_value)
            if normalized_rgb is not None:
                self._rgb_color = normalized_rgb

    @property
    def is_on(self) -> bool:
        return self._is_on

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        """Gibt die aktuell gesetzte RGB-Farbe an Home Assistant zurück."""
        return self._rgb_color

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._is_on = True

        # 1. Synchronisation: Wenn das Select auf "Aus" steht, schalte es auf "Immer"
        select_entity_id = async_get_entity_id_by_unique_id(
            self.hass, "select", self._target_select_unique_id
        )
        if select_entity_id:
            select_state = self.hass.states.get(select_entity_id)
            if select_state and select_state.state == "Aus":
                await self.hass.services.async_call(
                    "select",
                    "select_option",
                    {"entity_id": select_entity_id, "option": "Immer"},
                    blocking=True,
                )

        # 2. Farbwahl verarbeiten und in Hex umrechnen
        if ATTR_RGB_COLOR in kwargs:
            normalized_rgb = normalize_rgb_color(kwargs[ATTR_RGB_COLOR])
            if normalized_rgb is not None:
                self._rgb_color = normalized_rgb

        # Auch ohne neue Farbe wird die gespeicherte Farbe wieder an die Uhr gesendet.
        hex_color = color_rgb_to_hex(*self._rgb_color).upper()
        await async_set_background_color(self.hass, self._host, hex_color)

        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._is_on = False

        # Synchronisation: Wenn das Licht aus geht, stelle das Select auf "Aus"
        # Hinweis: Das Select wird dann seinerseits "bgce=0" an die Uhr senden.
        select_entity_id = async_get_entity_id_by_unique_id(
            self.hass, "select", self._target_select_unique_id
        )
        if select_entity_id:
            select_state = self.hass.states.get(select_entity_id)
            if select_state and select_state.state != "Aus":
                await self.hass.services.async_call(
                    "select",
                    "select_option",
                    {"entity_id": select_entity_id, "option": "Aus"},
                    blocking=True,
                )

        self.async_write_ha_state()
