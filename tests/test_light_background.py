import sys
import types
import unittest
from types import SimpleNamespace
from typing import ClassVar
from unittest.mock import AsyncMock, patch


def _install_homeassistant_stubs() -> None:
    sys.modules.setdefault("homeassistant", types.ModuleType("homeassistant"))

    sys.modules.setdefault(
        "homeassistant.components",
        types.ModuleType("homeassistant.components"),
    )
    light = types.ModuleType("homeassistant.components.light")

    class ColorMode:
        RGB = "rgb"

    class LightEntity:
        async def async_added_to_hass(self):
            return None

        def async_write_ha_state(self):
            return None

    light.LightEntity = LightEntity
    light.ColorMode = ColorMode
    light.ATTR_RGB_COLOR = "rgb_color"
    sys.modules.setdefault("homeassistant.components.light", light)

    select = types.ModuleType("homeassistant.components.select")

    class SelectEntity:
        async def async_added_to_hass(self):
            return None

        def async_write_ha_state(self):
            return None

    select.SelectEntity = SelectEntity
    sys.modules.setdefault("homeassistant.components.select", select)

    text = types.ModuleType("homeassistant.components.text")

    class TextEntity:
        def async_write_ha_state(self):
            return None

    text.TextEntity = TextEntity
    sys.modules.setdefault("homeassistant.components.text", text)

    const = sys.modules.setdefault(
        "homeassistant.const",
        types.ModuleType("homeassistant.const"),
    )
    const.CONF_HOST = "host"
    const.CONF_SCAN_INTERVAL = "scan_interval"
    const.STATE_ON = "on"
    const.STATE_OFF = "off"

    class Platform:
        BUTTON = "button"
        SELECT = "select"
        TEXT = "text"
        SWITCH = "switch"
        LIGHT = "light"
        SENSOR = "sensor"
        NOTIFY = "notify"

    const.Platform = Platform
    const.EntityCategory = SimpleNamespace(CONFIG="config")

    core = sys.modules.setdefault(
        "homeassistant.core",
        types.ModuleType("homeassistant.core"),
    )

    class HomeAssistant:
        pass

    class ServiceCall:
        def __init__(self, data=None):
            self.data = data or {}

    core.HomeAssistant = HomeAssistant
    core.ServiceCall = ServiceCall

    config_entries = sys.modules.setdefault(
        "homeassistant.config_entries",
        types.ModuleType("homeassistant.config_entries"),
    )

    class ConfigEntry:
        @classmethod
        def __class_getitem__(cls, item):
            return cls

    config_entries.ConfigEntry = ConfigEntry

    sys.modules.setdefault(
        "homeassistant.helpers",
        types.ModuleType("homeassistant.helpers"),
    )
    entity = types.ModuleType("homeassistant.helpers.entity")

    class Entity:
        pass

    entity.Entity = Entity
    sys.modules.setdefault("homeassistant.helpers.entity", entity)

    restore_state = types.ModuleType("homeassistant.helpers.restore_state")

    class RestoreEntity:
        _last_state = None

        async def async_added_to_hass(self):
            return None

        async def async_get_last_state(self):
            return self._last_state

    restore_state.RestoreEntity = RestoreEntity
    sys.modules.setdefault("homeassistant.helpers.restore_state", restore_state)

    device_registry = types.ModuleType("homeassistant.helpers.device_registry")

    class DeviceInfo(dict):
        pass

    device_registry.DeviceInfo = DeviceInfo
    sys.modules.setdefault("homeassistant.helpers.device_registry", device_registry)

    entity_platform = types.ModuleType("homeassistant.helpers.entity_platform")
    entity_platform.AddEntitiesCallback = object
    sys.modules.setdefault("homeassistant.helpers.entity_platform", entity_platform)

    entity_registry = types.ModuleType("homeassistant.helpers.entity_registry")

    class EntityRegistry:
        def async_get_entity_id(self, platform, domain, unique_id):
            return None

    entity_registry.async_get = lambda hass: EntityRegistry()
    sys.modules.setdefault("homeassistant.helpers.entity_registry", entity_registry)

    aiohttp_client = sys.modules.setdefault(
        "homeassistant.helpers.aiohttp_client",
        types.ModuleType("homeassistant.helpers.aiohttp_client"),
    )
    aiohttp_client.async_get_clientsession = lambda hass: object()

    sys.modules.setdefault("homeassistant.util", types.ModuleType("homeassistant.util"))
    util_color = types.ModuleType("homeassistant.util.color")
    util_color.color_rgb_to_hex = lambda red, green, blue: (
        f"#{red:02X}{green:02X}{blue:02X}"
    )
    sys.modules.setdefault("homeassistant.util.color", util_color)


_install_homeassistant_stubs()


class _DummyEntry:
    entry_id = "entry-1"
    data: ClassVar[dict[str, str]] = {"host": "1.2.3.4"}


class _DummyStates:
    def __init__(self):
        self.states = {}

    def get(self, entity_id):
        return self.states.get(entity_id)


class _DummyServices:
    def __init__(self):
        self.async_call = AsyncMock()


class _DummyHass:
    def __init__(self):
        self.states = _DummyStates()
        self.services = _DummyServices()


class _DummyDeviceInfo(dict):
    pass


class WortuhrBackgroundLightTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        import custom_components.wortuhr.light_background as module

        self.module = module
        self.hass = _DummyHass()
        self.entity = module.WortuhrBackgroundLight(
            hass=self.hass,
            config_entry=_DummyEntry(),
            device_info=_DummyDeviceInfo(),
            host="1.2.3.4",
        )

    def test_normalize_rgb_accepts_valid_colors(self):
        self.assertEqual(self.module.normalize_rgb_color([26, 0, 188]), (26, 0, 188))

    def test_normalize_rgb_rejects_invalid_colors(self):
        invalid_values = (
            None,
            "1A00BC",
            (26, 0),
            (256, 0, 188),
            (-1, 0, 188),
            (26, 0.5, 188),
            (True, 0, 188),
        )
        for value in invalid_values:
            with self.subTest(value=value):
                self.assertIsNone(self.module.normalize_rgb_color(value))

    async def test_turn_on_sends_saved_default_color_without_rgb(self):
        with patch.object(
            self.module,
            "async_set_background_color",
            new=AsyncMock(return_value="ok"),
        ) as set_color:
            await self.entity.async_turn_on()

        set_color.assert_awaited_once_with(self.hass, "1.2.3.4", "#1A00BC")
        self.assertTrue(self.entity.is_on)

    async def test_turn_on_saves_and_sends_rgb_color(self):
        with patch.object(
            self.module,
            "async_set_background_color",
            new=AsyncMock(return_value="ok"),
        ) as set_color:
            await self.entity.async_turn_on(rgb_color=[255, 128, 0])

        self.assertEqual(self.entity.rgb_color, (255, 128, 0))
        set_color.assert_awaited_once_with(self.hass, "1.2.3.4", "#FF8000")

    async def test_turn_on_rejects_invalid_rgb_and_keeps_saved_color(self):
        with patch.object(
            self.module,
            "async_set_background_color",
            new=AsyncMock(return_value="ok"),
        ) as set_color:
            await self.entity.async_turn_on(rgb_color=(999, 0, 188))

        self.assertEqual(self.entity.rgb_color, (26, 0, 188))
        set_color.assert_awaited_once_with(self.hass, "1.2.3.4", "#1A00BC")

    async def test_turn_on_changes_off_select_to_immer(self):
        self.hass.states.states["select.wortuhr_background"] = SimpleNamespace(
            state="Aus"
        )

        with (
            patch.object(
                self.module,
                "async_get_entity_id_by_unique_id",
                return_value="select.wortuhr_background",
            ),
            patch.object(
                self.module,
                "async_set_background_color",
                new=AsyncMock(return_value="ok"),
            ),
        ):
            await self.entity.async_turn_on()

        self.hass.services.async_call.assert_awaited_once_with(
            "select",
            "select_option",
            {"entity_id": "select.wortuhr_background", "option": "Immer"},
            blocking=True,
        )

    async def test_turn_off_changes_select_to_aus(self):
        self.hass.states.states["select.wortuhr_background"] = SimpleNamespace(
            state="Immer"
        )

        with patch.object(
            self.module,
            "async_get_entity_id_by_unique_id",
            return_value="select.wortuhr_background",
        ):
            await self.entity.async_turn_off()

        self.assertFalse(self.entity.is_on)
        self.hass.services.async_call.assert_awaited_once_with(
            "select",
            "select_option",
            {"entity_id": "select.wortuhr_background", "option": "Aus"},
            blocking=True,
        )

    async def test_restore_state_accepts_valid_rgb(self):
        self.entity._last_state = SimpleNamespace(
            state="on",
            attributes={"rgb_color": [12, 34, 56]},
        )

        await self.entity.async_added_to_hass()

        self.assertTrue(self.entity.is_on)
        self.assertEqual(self.entity.rgb_color, (12, 34, 56))

    async def test_restore_state_rejects_invalid_rgb(self):
        self.entity._last_state = SimpleNamespace(
            state="off",
            attributes={"rgb_color": [12, 34, 999]},
        )

        await self.entity.async_added_to_hass()

        self.assertFalse(self.entity.is_on)
        self.assertEqual(self.entity.rgb_color, (26, 0, 188))


class WortuhrBackgroundOptionSelectTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        import custom_components.wortuhr.select_background_option as module

        self.module = module
        self.hass = _DummyHass()
        self.entity = module.WortuhrBackgroundOptionSelect(
            hass=self.hass,
            config_entry=_DummyEntry(),
            device_info=_DummyDeviceInfo(),
            host="1.2.3.4",
        )

    async def test_invalid_option_is_ignored(self):
        with patch.object(
            self.module,
            "async_set_setting",
            new=AsyncMock(return_value="ok"),
        ) as set_setting:
            await self.entity.async_select_option("Unbekannt")

        set_setting.assert_not_awaited()

    async def test_off_option_turns_off_background_light(self):
        self.hass.states.states["light.wortuhr_background"] = SimpleNamespace(
            state="on"
        )

        with (
            patch.object(
                self.module,
                "async_set_setting",
                new=AsyncMock(return_value="ok"),
            ) as set_setting,
            patch(
                "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
                return_value="light.wortuhr_background",
            ),
        ):
            await self.entity.async_select_option("Aus")

        set_setting.assert_awaited_once_with(self.hass, "1.2.3.4", "bgce", 0)
        self.assertEqual(self.entity.current_option, "Aus")
        self.hass.services.async_call.assert_awaited_once_with(
            "light",
            "turn_off",
            {"entity_id": "light.wortuhr_background"},
            blocking=True,
        )

    async def test_always_option_turns_on_background_light(self):
        self.hass.states.states["light.wortuhr_background"] = SimpleNamespace(
            state="off"
        )

        with (
            patch.object(
                self.module,
                "async_set_setting",
                new=AsyncMock(return_value="ok"),
            ) as set_setting,
            patch(
                "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
                return_value="light.wortuhr_background",
            ),
        ):
            await self.entity.async_select_option("Immer")

        set_setting.assert_awaited_once_with(self.hass, "1.2.3.4", "bgce", 2)
        self.hass.services.async_call.assert_awaited_once_with(
            "light",
            "turn_on",
            {"entity_id": "light.wortuhr_background"},
            blocking=True,
        )

    async def test_restore_valid_and_invalid_background_options(self):
        self.entity._last_state = SimpleNamespace(state="Immer")
        await self.entity.async_added_to_hass()
        self.assertEqual(self.entity.current_option, "Immer")

        self.entity._last_state = SimpleNamespace(state="Unbekannt")
        await self.entity.async_added_to_hass()
        self.assertEqual(self.entity.current_option, "Aus")

    async def test_select_option_without_light_entity_stops(self):
        with (
            patch.object(
                self.module,
                "async_set_setting",
                new=AsyncMock(return_value="ok"),
            ),
            patch(
                "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
                return_value=None,
            ),
        ):
            await self.entity.async_select_option("Zeit")

        self.assertEqual(self.entity.current_option, "Zeit")


class WortuhrBackgroundColorPickerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        import custom_components.wortuhr.text_background_color_picker as module

        self.module = module
        self.hass = _DummyHass()
        self.entity = module.WortuhrBackgroundColorPicker(
            hass=self.hass,
            config_entry=_DummyEntry(),
            device_info=_DummyDeviceInfo(),
            host="1.2.3.4",
        )

    async def test_sets_value_with_hash_and_normalizes_uppercase(self):
        with patch.object(
            self.module,
            "async_set_background_color",
            new=AsyncMock(return_value="ok"),
        ) as set_color:
            await self.entity.async_set_value("1a00bc")

        set_color.assert_awaited_once_with(self.hass, "1.2.3.4", "#1A00BC")
        self.assertEqual(self.entity.native_value, "#1A00BC")

    async def test_preserves_valid_hash_value_in_uppercase(self):
        with patch.object(
            self.module,
            "async_set_background_color",
            new=AsyncMock(return_value="ok"),
        ):
            await self.entity.async_set_value("#ff8000")

        self.assertEqual(self.entity.native_value, "#FF8000")


if __name__ == "__main__":
    unittest.main()
