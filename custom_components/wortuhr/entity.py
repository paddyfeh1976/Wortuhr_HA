"""Base entity for the Wortuhr integration."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity


class WortuhrEntity(Entity):
    """Common base class for Wortuhr entities."""

    _attr_has_entity_name = True

    def _set_device_info(self, device_info: DeviceInfo) -> None:
        """Set shared device information."""
        self._attr_device_info = device_info

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device information shared by this integration's entities."""
        return self._attr_device_info
