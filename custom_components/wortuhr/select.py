"""Select platform for Wortuhr."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .helpers import build_device_info
from .select_background_option import WortuhrBackgroundOptionSelect
from .select_event_post_ani import WortuhrPostAnimationSelect
from .select_event_pre_ani import WortuhrPreAnimationSelect
from .select_led_change import WortuhrLedChangeSelect
from .select_message_text_color import WortuhrMessageTextColorSelect
from .select_minute_led_change import WortuhrMinuteLedChangeSelect


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Wortuhr select entity."""
    host = config_entry.data.get(CONF_HOST)

    device_info = build_device_info(host)

    async_add_entities(
        [
            WortuhrMessageTextColorSelect(hass, config_entry, device_info, host),
            WortuhrPreAnimationSelect(hass, config_entry, device_info, host),
            WortuhrPostAnimationSelect(hass, config_entry, device_info, host),
            WortuhrBackgroundOptionSelect(hass, config_entry, device_info, host),
            WortuhrLedChangeSelect(hass, config_entry, device_info, host),
            WortuhrMinuteLedChangeSelect(hass, config_entry, device_info, host),
        ]
    )
