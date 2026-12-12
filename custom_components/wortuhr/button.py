"""Button platform for Wortuhr."""

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .button_event import WortuhrShowEventButton
from .button_message import WortuhrShowMessageButton
from .const import COLOR_OPTIONS, EVENT_ANIMATION_OPTIONS
from .entity import WortuhrEntity
from .helpers import async_get_entity_id_by_unique_id, build_device_info
from .services import (
    async_mp3_reset,
    async_reboot,
    async_show_event,
    async_show_text,
    async_wifi_reset,
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up button entities for Wortuhr."""
    host = config_entry.data.get(CONF_HOST)

    device_info = build_device_info(host)

    buttons = [
        WortuhrRebootButton(hass, config_entry, device_info, host),
        WortuhrWiFiResetButton(hass, config_entry, device_info, host),
        WortuhrMp3ResetButton(hass, config_entry, device_info, host),
        WortuhrShowMessageButton(hass, config_entry, device_info, host),
        WortuhrShowEventButton(hass, config_entry, device_info, host),
        WortuhrShowMessageOrEventButton(hass, config_entry, device_info, host),
    ]

    async_add_entities(buttons)


class WortuhrButton(WortuhrEntity, ButtonEntity):
    """Base class for Wortuhr button entities."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        """Initialize the button entity."""
        self.hass = hass
        self.config_entry = config_entry
        self._device_info = device_info
        self._host = host
        self._set_device_info(device_info)


class WortuhrRebootButton(WortuhrButton):
    """Button entity for rebooting Wortuhr."""

    _attr_translation_key = "reboot"
    _attr_icon = "mdi:restart"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        super().__init__(hass, config_entry, device_info, host)
        self._attr_unique_id = f"wortuhr_reboot_{config_entry.entry_id}"

    async def async_press(self) -> None:
        """Handle button press."""
        await async_reboot(self.hass, self._host)


class WortuhrWiFiResetButton(WortuhrButton):
    """Button entity for WiFi reset."""

    _attr_translation_key = "wifi_reset"
    _attr_icon = "mdi:wifi-remove"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        super().__init__(hass, config_entry, device_info, host)
        self._attr_unique_id = f"wortuhr_wifi_reset_{config_entry.entry_id}"

    async def async_press(self) -> None:
        """Handle button press."""
        await async_wifi_reset(self.hass, self._host)


class WortuhrMp3ResetButton(WortuhrButton):
    """Button entity for MP3 reset."""

    _attr_translation_key = "mp3_reset"
    _attr_icon = "mdi:music-circle"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        super().__init__(hass, config_entry, device_info, host)
        self._attr_unique_id = f"wortuhr_mp3_reset_{config_entry.entry_id}"

    async def async_press(self) -> None:
        """Handle button press."""
        await async_mp3_reset(self.hass, self._host)


class WortuhrShowMessageOrEventButton(WortuhrButton):
    """Button that sends a message or event from the current input entities."""

    _attr_translation_key = "show_message_or_event"
    _attr_icon = "mdi:message-processing"

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        device_info: DeviceInfo,
        host: str,
    ) -> None:
        super().__init__(hass, config_entry, device_info, host)
        self._attr_unique_id = f"wortuhr_show_message_or_event_{config_entry.entry_id}"

    def _get_input_entity_ids(self) -> dict[str, str | None]:
        entry_id = self.config_entry.entry_id
        return {
            "message_text_entity_id": async_get_entity_id_by_unique_id(
                self.hass, "text", f"wortuhr_message_text_{entry_id}"
            ),
            "message_color_entity_id": async_get_entity_id_by_unique_id(
                self.hass, "select", f"wortuhr_message_color_select_{entry_id}"
            ),
            "pre_animation_entity_id": async_get_entity_id_by_unique_id(
                self.hass, "select", f"wortuhr_pre_animation_select_{entry_id}"
            ),
            "post_animation_entity_id": async_get_entity_id_by_unique_id(
                self.hass, "select", f"wortuhr_post_animation_select_{entry_id}"
            ),
        }

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Expose input entity IDs to the Wortuhr dashboard card."""
        return self._get_input_entity_ids()

    async def async_press(self) -> None:
        """Send an event when an animation is selected, otherwise send plain text."""
        entity_ids = self._get_input_entity_ids()
        message_entity_id = entity_ids["message_text_entity_id"]
        color_entity_id = entity_ids["message_color_entity_id"]
        pre_animation_entity_id = entity_ids["pre_animation_entity_id"]
        post_animation_entity_id = entity_ids["post_animation_entity_id"]

        message_state = (
            self.hass.states.get(message_entity_id) if message_entity_id else None
        )
        color_state = self.hass.states.get(color_entity_id) if color_entity_id else None
        pre_animation_state = (
            self.hass.states.get(pre_animation_entity_id)
            if pre_animation_entity_id
            else None
        )
        post_animation_state = (
            self.hass.states.get(post_animation_entity_id)
            if post_animation_entity_id
            else None
        )

        text = message_state.state if message_state else ""
        color = COLOR_OPTIONS.get(color_state.state, 0) if color_state else 0
        pre_animation = (
            EVENT_ANIMATION_OPTIONS.get(pre_animation_state.state, "")
            if pre_animation_state
            else ""
        )
        post_animation = (
            EVENT_ANIMATION_OPTIONS.get(post_animation_state.state, "")
            if post_animation_state
            else ""
        )

        if pre_animation or post_animation:
            await async_show_event(
                self.hass,
                self._host,
                text,
                color,
                pre_animation,
                post_animation,
                0,
            )
        else:
            await async_show_text(self.hass, self._host, text, color, 0)
