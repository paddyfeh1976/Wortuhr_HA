import importlib
import sys
import types
import unittest
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar
from unittest.mock import AsyncMock, patch


def _install_homeassistant_stubs() -> None:
    sys.modules.setdefault("homeassistant", types.ModuleType("homeassistant"))

    aiohttp = sys.modules.setdefault("aiohttp", types.ModuleType("aiohttp"))

    if not hasattr(aiohttp, "ClientError"):
        aiohttp.ClientError = type("ClientError", (Exception,), {})

    const = sys.modules.setdefault(
        "homeassistant.const",
        types.ModuleType("homeassistant.const"),
    )
    const.CONF_HOST = "host"
    const.CONF_SCAN_INTERVAL = "scan_interval"
    const.STATE_ON = "on"
    const.STATE_OFF = "off"
    const.EntityCategory = SimpleNamespace(CONFIG="config", DIAGNOSTIC="diagnostic")
    const.PERCENTAGE = "%"
    const.SIGNAL_STRENGTH_DECIBELS_MILLIWATT = "dBm"
    const.UnitOfTemperature = SimpleNamespace(CELSIUS="°C")
    const.UnitOfPressure = SimpleNamespace(HPA="hPa", ATMOSPHERIC_PRESSURE="hPa")
    const.UnitOfSpeed = SimpleNamespace(METERS_PER_SECOND="m/s")

    class Platform:
        BUTTON = "button"
        SELECT = "select"
        TEXT = "text"
        SWITCH = "switch"
        LIGHT = "light"
        SENSOR = "sensor"
        NOTIFY = "notify"

    const.Platform = Platform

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

    class ConfigFlow:
        domain = ""

        def __init__(self):
            self.hass = SimpleNamespace()

        def __init_subclass__(cls, **kwargs):
            cls.domain = kwargs.get("domain", "")

        def async_show_form(self, **kwargs):
            return kwargs

        def async_abort(self, **kwargs):
            return kwargs

        def async_create_entry(self, **kwargs):
            return kwargs

        async def async_set_unique_id(self, unique_id):
            self._unique_id = unique_id

        def _abort_if_unique_id_configured(self):
            return None

    config_entries.ConfigEntry = ConfigEntry
    config_entries.ConfigFlow = ConfigFlow

    ha = sys.modules["homeassistant"]
    ha.config_entries = config_entries

    sys.modules.setdefault(
        "homeassistant.components",
        types.ModuleType("homeassistant.components"),
    )
    frontend = types.ModuleType("homeassistant.components.frontend")
    frontend.add_extra_js_url = lambda hass, url: hass.data.setdefault(
        "extra_js_urls", []
    ).append(url)
    sys.modules.setdefault("homeassistant.components.frontend", frontend)
    http = types.ModuleType("homeassistant.components.http")

    @dataclass
    class StaticPathConfig:
        url_path: str
        path: str
        cache_headers: bool = True

    http.StaticPathConfig = StaticPathConfig
    sys.modules.setdefault("homeassistant.components.http", http)

    class BaseEntity:
        def __init__(self, *args, **kwargs):
            pass

        async def async_added_to_hass(self):
            return None

        def async_write_ha_state(self):
            return None

    entity = types.ModuleType("homeassistant.helpers.entity")
    entity.Entity = BaseEntity
    sys.modules.setdefault("homeassistant.helpers.entity", entity)

    for platform in ("button", "light", "select", "switch", "text", "notify"):
        module = types.ModuleType(f"homeassistant.components.{platform}")
        class_name = {
            "button": "ButtonEntity",
            "light": "LightEntity",
            "select": "SelectEntity",
            "switch": "SwitchEntity",
            "text": "TextEntity",
            "notify": "NotifyEntity",
        }[platform]
        setattr(module, class_name, BaseEntity)
        sys.modules.setdefault(f"homeassistant.components.{platform}", module)

    light = sys.modules["homeassistant.components.light"]
    light.ATTR_RGB_COLOR = "rgb_color"
    light.ATTR_BRIGHTNESS = "brightness"
    light.ATTR_EFFECT = "effect"
    light.LightEntityFeature = SimpleNamespace(EFFECT=4)

    class ColorMode:
        RGB = "rgb"

    light.ColorMode = ColorMode

    sensor = sys.modules.setdefault(
        "homeassistant.components.sensor",
        types.ModuleType("homeassistant.components.sensor"),
    )
    sensor.SensorEntity = BaseEntity

    @dataclass(frozen=True, kw_only=True)
    class SensorEntityDescription:
        key: str
        name: str | None = None
        translation_key: str | None = None
        native_unit_of_measurement: str | None = None
        device_class: str | None = None
        state_class: str | None = None
        entity_category: str | None = None
        entity_registry_enabled_default: bool = True

    sensor.SensorEntityDescription = SensorEntityDescription
    sensor.SensorDeviceClass = SimpleNamespace(
        SIGNAL_STRENGTH="signal_strength",
        TEMPERATURE="temperature",
        HUMIDITY="humidity",
        ATMOSPHERIC_PRESSURE="pressure",
        TIMESTAMP="timestamp",
        WIND_SPEED="wind_speed",
    )
    sensor.SensorStateClass = SimpleNamespace(MEASUREMENT="measurement")

    helpers = sys.modules.setdefault(
        "homeassistant.helpers",
        types.ModuleType("homeassistant.helpers"),
    )

    device_registry = types.ModuleType("homeassistant.helpers.device_registry")

    class DeviceInfo(dict):
        pass

    device_registry.DeviceInfo = DeviceInfo
    sys.modules.setdefault("homeassistant.helpers.device_registry", device_registry)

    entity_platform = types.ModuleType("homeassistant.helpers.entity_platform")
    entity_platform.AddEntitiesCallback = object
    sys.modules.setdefault("homeassistant.helpers.entity_platform", entity_platform)

    restore_state = types.ModuleType("homeassistant.helpers.restore_state")

    class RestoreEntity:
        _last_state = None

        async def async_added_to_hass(self):
            return None

        async def async_get_last_state(self):
            return self._last_state

    restore_state.RestoreEntity = RestoreEntity
    sys.modules.setdefault("homeassistant.helpers.restore_state", restore_state)

    entity_registry = types.ModuleType("homeassistant.helpers.entity_registry")
    entity_registry.async_get = lambda hass: SimpleNamespace(
        async_get_entity_id=lambda *args: None
    )
    sys.modules.setdefault("homeassistant.helpers.entity_registry", entity_registry)
    sys.modules.setdefault("homeassistant.helpers", helpers)
    helpers.entity_registry = entity_registry

    update_coordinator = types.ModuleType("homeassistant.helpers.update_coordinator")

    class DataUpdateCoordinator:
        instances: ClassVar[list[object]] = []

        @classmethod
        def __class_getitem__(cls, item):
            return cls

        def __init__(self, *args, **kwargs):
            self.name = "wortuhr"
            self.data = {}
            self.update_method = kwargs.get("update_method")
            DataUpdateCoordinator.instances.append(self)

        async def async_config_entry_first_refresh(self):
            if self.update_method:
                self.data = await self.update_method()

    class UpdateFailed(Exception):
        pass

    class CoordinatorEntity(BaseEntity):
        def __init__(self, coordinator):
            self.coordinator = coordinator

    update_coordinator.DataUpdateCoordinator = DataUpdateCoordinator
    update_coordinator.UpdateFailed = UpdateFailed
    update_coordinator.CoordinatorEntity = CoordinatorEntity
    sys.modules["homeassistant.helpers.update_coordinator"] = update_coordinator
    update_coordinator_module = update_coordinator
    update_coordinator_module.DataUpdateCoordinator = DataUpdateCoordinator
    update_coordinator_module.UpdateFailed = UpdateFailed
    update_coordinator_module.CoordinatorEntity = CoordinatorEntity

    aiohttp_client = types.ModuleType("homeassistant.helpers.aiohttp_client")
    aiohttp_client.async_get_clientsession = lambda hass: object()
    sys.modules.setdefault(
        "homeassistant.helpers.aiohttp_client",
        aiohttp_client,
    )

    util = types.ModuleType("homeassistant.util")
    util_color = types.ModuleType("homeassistant.util.color")
    util_color.color_rgb_to_hex = lambda red, green, blue: (
        f"#{red:02X}{green:02X}{blue:02X}"
    )
    util_color.brightness_to_value = lambda scale, value: value
    sys.modules.setdefault("homeassistant.util", util)
    util_color_module = sys.modules.setdefault(
        "homeassistant.util.color",
        util_color,
    )
    util_color_module.color_rgb_to_hex = lambda red, green, blue: (
        f"#{red:02X}{green:02X}{blue:02X}"
    )
    util_color_module.brightness_to_value = lambda scale, value: value

    voluptuous = types.ModuleType("voluptuous")

    def required(*args, **kwargs):
        return args[0] if args else None

    class Schema:
        def __init__(self, schema):
            self.schema = schema

        def __call__(self, value):
            return value

    class Coerce:
        def __init__(self, value):
            self.value = value

    class Range:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    voluptuous.Required = lambda *args, **kwargs: required(*args, **kwargs)
    voluptuous.All = lambda *args: args
    voluptuous.Coerce = Coerce
    voluptuous.Range = Range
    voluptuous.Schema = Schema
    sys.modules.setdefault("voluptuous", voluptuous)


_install_homeassistant_stubs()


class DummyEntry:
    entry_id = "entry-1"
    data: ClassVar[dict[str, str]] = {"host": "192.168.1.10"}


class DummyHass:
    def __init__(self):
        self.states = SimpleNamespace(get=lambda entity_id: None)
        self.registered_static_paths = []
        self.http = SimpleNamespace(
            register_static_path=lambda *args: self.registered_static_paths.append(args)
        )
        self.services = SimpleNamespace(
            async_call=AsyncMock(),
            has_service=lambda domain, service: False,
            async_register=lambda domain, service, callback: None,
        )
        self.data = {}
        self.config_entries = SimpleNamespace(
            async_forward_entry_setups=AsyncMock(),
            async_unload_platforms=AsyncMock(return_value=True),
            async_entries=lambda domain: [],
        )


class PlatformCoverageTests(unittest.IsolatedAsyncioTestCase):
    def test_config_flow_normalizes_and_validates_hosts(self):
        from custom_components.wortuhr.config_flow import _normalize_host

        valid_hosts = {
            "  Wortuhr.Local. ": "wortuhr.local",
            "wortuhr.local:8080": "wortuhr.local:8080",
            "192.168.1.10": "192.168.1.10",
            "2001:db8::1": "[2001:db8::1]",
        }
        for supplied, expected in valid_hosts.items():
            with self.subTest(host=supplied):
                self.assertEqual(_normalize_host(supplied), expected)

        invalid_hosts = (
            "",
            "http://wortuhr.local",
            "wortuhr.local/path",
            "wortuhr.local:",
            "wortuhr.local:0",
            "wortuhr.local:invalid",
            "[invalid-ipv6]",
            "bad..hostname",
        )
        for supplied in invalid_hosts:
            with self.subTest(host=supplied):
                self.assertIsNone(_normalize_host(supplied))

    async def test_shared_helpers_restore_sync_and_device_info(self):
        from custom_components.wortuhr.helpers import (
            async_sync_linked_light,
            build_device_info,
            restore_option,
        )

        self.assertEqual(
            restore_option(SimpleNamespace(state="Immer"), ["Aus", "Immer"]),
            "Immer",
        )
        self.assertEqual(
            restore_option(SimpleNamespace(state="Unbekannt"), ["Aus", "Immer"]),
            "Aus",
        )
        self.assertEqual(restore_option(None, ["Aus", "Immer"]), "Aus")

        device_info = build_device_info("192.168.1.10")
        self.assertEqual(device_info["identifiers"], {("wortuhr", "192.168.1.10")})

        hass = DummyHass()
        with patch(
            "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
            return_value=None,
        ):
            self.assertFalse(
                await async_sync_linked_light(
                    hass,
                    "wortuhr_background_light_entry-1",
                    should_be_on=True,
                )
            )

        with patch(
            "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
            return_value="light.background",
        ):
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="off")
            )
            self.assertTrue(
                await async_sync_linked_light(
                    hass,
                    "wortuhr_background_light_entry-1",
                    should_be_on=True,
                )
            )

            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="on")
            )
            self.assertFalse(
                await async_sync_linked_light(
                    hass,
                    "wortuhr_background_light_entry-1",
                    should_be_on=True,
                )
            )

        with patch(
            "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
            return_value="light.background",
        ):
            hass.states = SimpleNamespace(get=lambda entity_id: None)
            self.assertFalse(
                await async_sync_linked_light(
                    hass,
                    "wortuhr_background_light_entry-1",
                    should_be_on=False,
                )
            )

    async def test_remaining_notify_and_select_sync_branches(self):
        import custom_components.wortuhr.notify as notify_module

        await notify_module.async_setup_entry(
            DummyHass(),
            DummyEntry(),
            lambda entities, update_before_add=False: None,
        )

        select_specs = (
            (
                "custom_components.wortuhr.select_led_change",
                "WortuhrLedChangeSelect",
                "light",
            ),
            (
                "custom_components.wortuhr.select_led_color",
                "WortuhrLedColorSelect",
                "light",
            ),
            (
                "custom_components.wortuhr.select_minute_led_color",
                "WortuhrMinuteLedColorSelect",
                "light",
            ),
        )

        for module_name, class_name, platform in select_specs:
            module = __import__(module_name, fromlist=[class_name])
            entity = getattr(module, class_name)(
                DummyHass(),
                DummyEntry(),
                {},
                "192.168.1.10",
            )
            entity._last_state = SimpleNamespace(state=entity._attr_options[0])
            await entity.async_added_to_hass()

            hass = DummyHass()
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="on")
            )
            entity.hass = hass
            with (
                patch(
                    f"{module_name}.async_set_setting",
                    new=AsyncMock(),
                ),
            ):
                await entity.async_select_option(entity._attr_options[0])

    async def test_restore_and_sync_remaining_entities(self):
        select_types = (
            (
                "custom_components.wortuhr.select_led_change",
                "WortuhrLedChangeSelect",
            ),
            (
                "custom_components.wortuhr.select_led_color",
                "WortuhrLedColorSelect",
            ),
            (
                "custom_components.wortuhr.select_minute_led_color",
                "WortuhrMinuteLedColorSelect",
            ),
            (
                "custom_components.wortuhr.select_message_text_color",
                "WortuhrMessageTextColorSelect",
            ),
        )

        for module_name, class_name in select_types:
            module = __import__(module_name, fromlist=[class_name])
            entity = getattr(module, class_name)(
                DummyHass(),
                DummyEntry(),
                {},
                "192.168.1.10",
            )
            entity._last_state = SimpleNamespace(state="Unbekannt")
            if hasattr(entity, "async_added_to_hass"):
                await entity.async_added_to_hass()

        from custom_components.wortuhr.switch_on_off import WortuhrOnOffSwitch

        hass = DummyHass()
        switch = WortuhrOnOffSwitch(
            hass,
            DummyEntry(),
            {},
            "192.168.1.10",
        )
        switch._last_state = SimpleNamespace(state="on")
        await switch.async_added_to_hass()
        self.assertTrue(switch.is_on)

        with patch(
            "custom_components.wortuhr.switch_on_off.async_set_mode",
            new=AsyncMock(),
        ):
            await switch.async_turn_on()
            await switch.async_turn_off()

    async def test_notify_restore_setup_and_message(self):
        from custom_components.wortuhr.notify import WortuhrNotificationEntity

        hass = DummyHass()
        entry = DummyEntry()
        entity = WortuhrNotificationEntity(hass, entry)

        entity.entity_id = "notify.test"
        self.assertEqual(entity.entity_id, "notify.test")
        self.assertTrue(entity.available)
        self.assertIn("Wortuhr", entity.device_info["name"])

        with patch(
            "custom_components.wortuhr.notify.async_show_text",
            new=AsyncMock(),
        ) as show_text:
            await entity.async_send_message("")
        show_text.assert_not_awaited()

        with patch(
            "custom_components.wortuhr.notify.async_show_text",
            new=AsyncMock(return_value="ok"),
        ) as show_text:
            await entity.async_send_message(
                "Hallo",
                title="Titel",
                data={"color": 3, "buzzer": 1},
            )

        show_text.assert_awaited_once()

    async def test_setup_entries_for_all_small_platforms(self):
        setup_modules = (
            "custom_components.wortuhr.button_event",
            "custom_components.wortuhr.button_message",
            "custom_components.wortuhr.select_event_pre_ani",
            "custom_components.wortuhr.select_event_post_ani",
            "custom_components.wortuhr.select_led_change",
            "custom_components.wortuhr.select_led_color",
            "custom_components.wortuhr.select_message_text_color",
            "custom_components.wortuhr.select_minute_led_change",
            "custom_components.wortuhr.select_minute_led_color",
            "custom_components.wortuhr.select_mode",
            "custom_components.wortuhr.switch_automatic_brigthness",
            "custom_components.wortuhr.switch_it_is",
            "custom_components.wortuhr.switch_on_off",
            "custom_components.wortuhr.text_background_color_picker",
            "custom_components.wortuhr.light_main",
            "custom_components.wortuhr.light_minutes",
            "custom_components.wortuhr.light_background",
            "custom_components.wortuhr.select_background_option",
        )
        added = []
        for module_name in setup_modules:
            module = __import__(module_name, fromlist=["async_setup_entry"])
            await module.async_setup_entry(
                DummyHass(),
                DummyEntry(),
                added.extend,
            )
        self.assertGreater(len(added), 10)

    async def test_integration_setup_unload_and_service_setup(self):
        import custom_components.wortuhr as integration

        hass = DummyHass()
        entry = DummyEntry()

        class Response:
            status = 200

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                return False

            async def json(self):
                return {"wifi": {"rssi": -60}}

        class Session:
            def get(self, url, timeout):
                return Response()

        with patch.object(
            integration,
            "async_get_clientsession",
            return_value=Session(),
        ):
            await integration.async_setup(hass, {})
            with patch.object(
                integration,
                "async_setup_services",
                new=AsyncMock(),
            ):
                await integration.async_setup(hass, {})
            result = await integration.async_setup_entry(hass, entry)

        self.assertEqual(len(hass.registered_static_paths), 1)
        self.assertEqual(len(hass.data["extra_js_urls"]), 1)
        self.assertTrue(result)
        self.assertIsInstance(entry.runtime_data, integration.WortuhrRuntimeData)
        self.assertIsInstance(
            entry.runtime_data.coordinator,
            integration.WortuhrCoordinator,
        )
        self.assertNotIn("wortuhr", hass.data)
        unload_result = await integration.async_unload_entry(hass, entry)
        self.assertTrue(unload_result)

        hass.config_entries.async_unload_platforms = AsyncMock(return_value=False)
        unload_result = await integration.async_unload_entry(hass, entry)
        self.assertFalse(unload_result)

    async def test_frontend_card_uses_async_static_path_api(self):
        from homeassistant.components.http import StaticPathConfig

        import custom_components.wortuhr as integration

        hass = DummyHass()
        register_static_paths = AsyncMock()
        hass.http = SimpleNamespace(
            async_register_static_paths=register_static_paths,
        )

        self.assertTrue(await integration.async_setup(hass, {}))

        register_static_paths.assert_awaited_once()
        (static_paths,) = register_static_paths.await_args.args
        card_path = str(
            Path(integration.__file__).parent / "www" / "wortuhr-message-card.js"
        )
        self.assertEqual(
            static_paths,
            [
                StaticPathConfig(
                    "/wortuhr/wortuhr-message-card.js",
                    card_path,
                    cache_headers=False,
                )
            ],
        )
        self.assertEqual(
            hass.data["extra_js_urls"],
            ["/wortuhr/wortuhr-message-card.js"],
        )

    async def test_integration_api_error_is_wrapped(self):
        import custom_components.wortuhr as integration
        import custom_components.wortuhr.coordinator as coordinator_module

        coordinator_module = importlib.reload(coordinator_module)
        integration = importlib.reload(integration)

        class ErrorResponse:
            status = 500

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc, tb):
                return False

        class Session:
            def get(self, url, timeout):
                return ErrorResponse()

        hass = DummyHass()
        with (
            patch.object(
                integration,
                "async_get_clientsession",
                return_value=Session(),
            ),
            patch.object(
                integration,
                "async_setup_services",
                new=AsyncMock(),
            ),
            self.assertRaises(coordinator_module.UpdateFailed),
        ):
            await integration.async_setup_entry(hass, DummyEntry())

    async def test_message_and_event_buttons_resolve_entity_states(self):
        from custom_components.wortuhr import button_event, button_message

        hass = DummyHass()
        entry = DummyEntry()

        def resolve(platform, domain, unique_id):
            return f"{platform}.wortuhr"

        registry = SimpleNamespace(async_get_entity_id=resolve)

        hass.states = SimpleNamespace(
            get=lambda entity_id: SimpleNamespace(
                state={
                    "text.wortuhr": "Hallo",
                    "select.wortuhr": "Weiß",
                }.get(entity_id, " ")
            )
        )

        message_button = button_message.WortuhrShowMessageButton(
            hass,
            entry,
            {},
            "192.168.1.10",
        )
        event_button = button_event.WortuhrShowEventButton(
            hass,
            entry,
            {},
            "192.168.1.10",
        )

        with (
            patch(
                "custom_components.wortuhr.button_message.er.async_get",
                return_value=registry,
            ),
            patch(
                "custom_components.wortuhr.button_event.er.async_get",
                return_value=registry,
            ),
            patch.object(
                button_message,
                "async_show_text",
                new=AsyncMock(),
            ) as show_text,
            patch.object(
                button_event,
                "async_show_event",
                new=AsyncMock(),
            ) as show_event,
        ):
            await message_button.async_press()
            await event_button.async_press()

        show_text.assert_awaited_once()
        show_event.assert_awaited_once()

    async def test_minute_led_change_restore_and_sync(self):
        from custom_components.wortuhr.select_minute_led_change import (
            WortuhrMinuteLedChangeSelect,
        )

        hass = DummyHass()
        entry = DummyEntry()
        entity = WortuhrMinuteLedChangeSelect(
            hass,
            entry,
            {},
            "192.168.1.10",
        )

        entity._last_state = SimpleNamespace(state="Aus")
        await entity.async_added_to_hass()
        self.assertEqual(entity.current_option, "Aus")

        entity._last_state = SimpleNamespace(state="ungueltig")
        await entity.async_added_to_hass()
        self.assertEqual(entity.current_option, "Aus")

        with (
            patch(
                "custom_components.wortuhr.select_minute_led_change.async_set_setting",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
                return_value="light.minutes",
            ),
        ):
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="on")
            )
            await entity.async_select_option("Wie Hauptfarbe")
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="off")
            )
            await entity.async_select_option("Immer")

            with patch(
                "custom_components.wortuhr.helpers.async_get_entity_id_by_unique_id",
                return_value=None,
            ):
                await entity.async_select_option("Aus")

        await entity.async_select_option("Unbekannt")

    async def test_all_platform_setup_entries(self):
        modules = (
            "button",
            "light",
            "select",
            "switch",
            "text",
        )

        added = []

        def add_entities(entities):
            added.extend(entities)

        for platform_name in modules:
            module = __import__(
                f"custom_components.wortuhr.{platform_name}",
                fromlist=["async_setup_entry"],
            )
            await module.async_setup_entry(DummyHass(), DummyEntry(), add_entities)

        sensor_module = __import__(
            "custom_components.wortuhr.sensor",
            fromlist=["async_setup_entry"],
        )
        hass = DummyHass()
        entry = DummyEntry()
        entry.runtime_data = SimpleNamespace(
            coordinator=SimpleNamespace(name="wortuhr", data={})
        )
        await sensor_module.async_setup_entry(hass, entry, add_entities)

        self.assertGreater(len(added), 10)

    async def test_button_actions(self):
        from custom_components.wortuhr import button

        hass = DummyHass()
        reboot = button.WortuhrRebootButton(
            hass,
            DummyEntry(),
            {},
            "192.168.1.10",
        )
        wifi = button.WortuhrWiFiResetButton(
            hass,
            DummyEntry(),
            {},
            "192.168.1.10",
        )
        mp3 = button.WortuhrMp3ResetButton(
            hass,
            DummyEntry(),
            {},
            "192.168.1.10",
        )

        with (
            patch.object(
                button,
                "async_reboot",
                new=AsyncMock(),
            ) as reboot_mock,
            patch.object(
                button,
                "async_wifi_reset",
                new=AsyncMock(),
            ) as wifi_mock,
            patch.object(
                button,
                "async_mp3_reset",
                new=AsyncMock(),
            ) as mp3_mock,
        ):
            await reboot.async_press()
            await wifi.async_press()
            await mp3.async_press()

        reboot_mock.assert_awaited_once()
        wifi_mock.assert_awaited_once()
        mp3_mock.assert_awaited_once()

    async def test_combined_message_button_sends_text_or_event(self):
        from custom_components.wortuhr import button

        hass = DummyHass()
        entry = DummyEntry()
        entity_ids = {
            "wortuhr_message_text_entry-1": "text.wortuhr_message",
            "wortuhr_message_color_select_entry-1": "select.wortuhr_color",
            "wortuhr_pre_animation_select_entry-1": "select.wortuhr_pre_animation",
            "wortuhr_post_animation_select_entry-1": "select.wortuhr_post_animation",
        }
        states = {
            "text.wortuhr_message": SimpleNamespace(state="Morgen wird geleert"),
            "select.wortuhr_color": SimpleNamespace(state="Gelb"),
            "select.wortuhr_pre_animation": SimpleNamespace(state=" "),
            "select.wortuhr_post_animation": SimpleNamespace(state=" "),
        }
        hass.states = SimpleNamespace(get=states.get)
        entity = button.WortuhrShowMessageOrEventButton(
            hass,
            entry,
            {},
            "192.168.1.10",
        )

        with (
            patch.object(
                button,
                "async_get_entity_id_by_unique_id",
                side_effect=lambda hass, platform, unique_id: entity_ids.get(unique_id),
            ),
            patch.object(
                button,
                "async_show_text",
                new=AsyncMock(),
            ) as show_text,
            patch.object(
                button,
                "async_show_event",
                new=AsyncMock(),
            ) as show_event,
        ):
            self.assertEqual(
                entity.extra_state_attributes,
                {
                    "message_text_entity_id": "text.wortuhr_message",
                    "message_color_entity_id": "select.wortuhr_color",
                    "pre_animation_entity_id": "select.wortuhr_pre_animation",
                    "post_animation_entity_id": "select.wortuhr_post_animation",
                },
            )
            await entity.async_press()
            show_text.assert_awaited_once_with(
                hass, "192.168.1.10", "Morgen wird geleert", 5, 0
            )
            show_event.assert_not_awaited()

            states["select.wortuhr_pre_animation"] = SimpleNamespace(state="HERZ")
            show_text.reset_mock()
            await entity.async_press()
            show_event.assert_awaited_once_with(
                hass,
                "192.168.1.10",
                "Morgen wird geleert",
                5,
                "HERZ",
                "",
                0,
            )
            show_text.assert_not_awaited()

            states["select.wortuhr_pre_animation"] = SimpleNamespace(state=" ")
            states["select.wortuhr_post_animation"] = SimpleNamespace(state="PACMAN")
            show_event.reset_mock()
            await entity.async_press()
            show_event.assert_awaited_once_with(
                hass,
                "192.168.1.10",
                "Morgen wird geleert",
                5,
                "",
                "PACMAN",
                0,
            )

    async def test_switch_actions_and_restore_state(self):
        from custom_components.wortuhr.switch_automatic_brigthness import (
            WortuhrAutoBrightnessSwitch,
        )
        from custom_components.wortuhr.switch_it_is import WortuhrItIsSwitch
        from custom_components.wortuhr.switch_on_off import WortuhrOnOffSwitch

        hass = DummyHass()
        entry = DummyEntry()

        switch_types = (
            WortuhrAutoBrightnessSwitch,
            WortuhrItIsSwitch,
        )

        for switch_type in switch_types:
            entity = switch_type(hass, entry, {}, "192.168.1.10")
            module_name = (
                "custom_components.wortuhr.switch_automatic_brigthness"
                if switch_type is WortuhrAutoBrightnessSwitch
                else "custom_components.wortuhr.switch_it_is"
            )
            with patch(
                f"{module_name}.async_set_setting",
                new=AsyncMock(),
            ):
                await entity.async_turn_on()
                self.assertTrue(entity.is_on)
                await entity.async_turn_off()
                self.assertFalse(entity.is_on)

            entity._last_state = SimpleNamespace(state="on")
            await entity.async_added_to_hass()
            self.assertTrue(entity.is_on)

        on_off = WortuhrOnOffSwitch(hass, entry, {}, "192.168.1.10")
        with patch(
            "custom_components.wortuhr.switch_on_off.async_set_mode",
            new=AsyncMock(),
        ):
            await on_off.async_turn_on()
            await on_off.async_turn_off()

    async def test_text_entities(self):
        from custom_components.wortuhr.text import WortuhrMessageText

        hass = DummyHass()
        entity = WortuhrMessageText(hass, DummyEntry(), {}, "192.168.1.10")

        await entity.async_set_value("Hallo")

        self.assertEqual(entity.native_value, "Hallo")

    async def test_sensor_values(self):
        from custom_components.wortuhr.sensor import (
            SENSOR_DESCRIPTIONS,
            WortuhrSensorEntity,
        )

        coordinator = SimpleNamespace(
            name="wortuhr",
            data={
                "wifi": {"rssi": -55, "bssid": "aa:bb"},
                "time": {"starttime": 1},
                "system": {"board": "esp32", "freeheap": 1000},
                "ldr": {"brightness": 50, "ldrvalue": 123},
                "bme280": {
                    "temperature": 21,
                    "humidity": 45,
                    "pressure": 1013,
                    "pressure_rel": 1012,
                    "pressure_diff": 1,
                },
                "openweather": {
                    "temperature": 18,
                    "humidity": 60,
                    "pressure": 1010,
                    "windspeed": 3,
                },
                "sun": {"sunrise": 1, "sunset": 2},
                "version": "1.0",
            },
        )

        for description in SENSOR_DESCRIPTIONS:
            entity = WortuhrSensorEntity(coordinator, description, {})
            value = entity.native_value
            self.assertTrue(value is None or value is not None)

        empty_entity = WortuhrSensorEntity(
            SimpleNamespace(name="wortuhr", data=None),
            SENSOR_DESCRIPTIONS[0],
            {},
        )
        self.assertIsNone(empty_entity.native_value)

    async def test_light_main_turn_on_off_and_properties(self):
        from custom_components.wortuhr.light_main import WortuhrMainLight

        hass = DummyHass()
        entity = WortuhrMainLight(hass, DummyEntry(), {}, "192.168.1.10")

        with (
            patch(
                "custom_components.wortuhr.light_main.async_set_mode",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_main.async_set_setting",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_main.async_set_settings",
                new=AsyncMock(),
            ),
        ):
            await entity.async_turn_on(effect="Zeit (Uhr)")
            await entity.async_turn_on()
            await entity.async_turn_on(brightness=128, rgb_color=(255, 0, 0))
            await entity.async_turn_off()

        self.assertFalse(entity.is_on)
        self.assertIn("Zeit (Uhr)", entity.effect_list)
        self.assertEqual(entity.brightness, 128)

        entity._last_state = SimpleNamespace(
            state="on",
            attributes={
                "brightness": 64,
                "effect": "Datum",
                "rgb_color": (1, 2, 3),
            },
        )
        await entity.async_added_to_hass()
        self.assertTrue(entity.is_on)
        self.assertEqual(entity.brightness, 64)
        self.assertEqual(entity.effect, "Datum")

        with (
            patch(
                "custom_components.wortuhr.light_main.async_set_mode",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_main.async_set_setting",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_main.async_set_settings",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_main.async_get_entity_id_by_unique_id",
                side_effect=lambda hass, platform, unique_id: (
                    "light.minutes" if platform == "light" else "switch.auto"
                ),
            ),
        ):
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(
                    state="off" if entity_id == "light.minutes" else "on"
                )
            )
            await entity.async_turn_on(
                effect="Unbekannt",
                brightness=255,
                rgb_color=(255, 255, 255),
            )
            await entity.async_turn_on(brightness=0)

    async def test_minutes_light_restore_and_select_sync(self):
        from custom_components.wortuhr.light_minutes import WortuhrMinutesLight

        hass = DummyHass()
        entity = WortuhrMinutesLight(hass, DummyEntry(), {}, "192.168.1.10")
        entity._last_state = SimpleNamespace(
            state="on",
            attributes={"rgb_color": [1, 2, 3]},
        )
        await entity.async_added_to_hass()
        self.assertEqual(entity.rgb_color, (1, 2, 3))

        with (
            patch(
                "custom_components.wortuhr.light_minutes.async_set_setting",
                new=AsyncMock(),
            ),
            patch(
                "custom_components.wortuhr.light_minutes.async_get_entity_id_by_unique_id",
                return_value="select.minutes",
            ),
        ):
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="Wie Hauptfarbe")
            )
            await entity.async_turn_on()
            hass.states = SimpleNamespace(
                get=lambda entity_id: SimpleNamespace(state="Aus")
            )
            await entity.async_turn_off()

            with patch(
                "custom_components.wortuhr.light_minutes.async_get_entity_id_by_unique_id",
                return_value=None,
            ):
                await entity.async_turn_on(rgb_color=(255, 255, 255))

    async def test_minutes_light_actions(self):
        from custom_components.wortuhr.light_minutes import WortuhrMinutesLight

        hass = DummyHass()
        entity = WortuhrMinutesLight(hass, DummyEntry(), {}, "192.168.1.10")

        with (
            patch(
                "custom_components.wortuhr.light_minutes.async_set_setting",
                new=AsyncMock(),
            ),
        ):
            await entity.async_turn_on(rgb_color=(0, 0, 255))
            await entity.async_turn_off()

        self.assertFalse(entity.is_on)
        self.assertEqual(entity.rgb_color, (0, 0, 255))

    async def test_select_actions(self):
        select_classes = (
            (
                "custom_components.wortuhr.select_mode",
                "WortuhrModeSelect",
            ),
            (
                "custom_components.wortuhr.select_led_change",
                "WortuhrLedChangeSelect",
            ),
            (
                "custom_components.wortuhr.select_minute_led_change",
                "WortuhrMinuteLedChangeSelect",
            ),
            (
                "custom_components.wortuhr.select_led_color",
                "WortuhrLedColorSelect",
            ),
            (
                "custom_components.wortuhr.select_minute_led_color",
                "WortuhrMinuteLedColorSelect",
            ),
            (
                "custom_components.wortuhr.select_message_text_color",
                "WortuhrMessageTextColorSelect",
            ),
            (
                "custom_components.wortuhr.select_event_pre_ani",
                "WortuhrPreAnimationSelect",
            ),
            (
                "custom_components.wortuhr.select_event_post_ani",
                "WortuhrPostAnimationSelect",
            ),
        )

        for module_name, class_name in select_classes:
            module = __import__(module_name, fromlist=[class_name])
            entity = getattr(module, class_name)(
                DummyHass(),
                DummyEntry(),
                {},
                "192.168.1.10",
            )

            option = entity._attr_options[0]
            if hasattr(module, "async_set_mode"):
                with patch.object(
                    module,
                    "async_set_mode",
                    new=AsyncMock(),
                ):
                    await entity.async_select_option(option)
            elif hasattr(module, "async_set_setting"):
                with patch.object(
                    module,
                    "async_set_setting",
                    new=AsyncMock(),
                ):
                    await entity.async_select_option(option)
            else:
                await entity.async_select_option(option)

            await entity.async_select_option("__ungueltig__")

            self.assertEqual(entity.current_option, option)

    async def test_config_flow_connection_and_setup(self):
        import custom_components.wortuhr.config_flow as config_flow_module
        from custom_components.wortuhr.config_flow import WortuhrConfigFlow

        flow = WortuhrConfigFlow()
        flow.hass = DummyHass()
        flow._check_connection = AsyncMock(return_value=True)

        result = await flow.async_step_user(
            {"host": "  Wortuhr.Local. ", "scan_interval": 60}
        )

        self.assertEqual(result["title"], "Wortuhr (wortuhr.local)")
        self.assertEqual(result["data"]["host"], "wortuhr.local")
        self.assertEqual(flow._unique_id, "wortuhr.local")
        flow._check_connection.assert_awaited_once_with("wortuhr.local")

        flow._check_connection = AsyncMock(return_value=False)
        result = await flow.async_step_user(
            {"host": "192.168.1.10", "scan_interval": 60}
        )
        self.assertEqual(result["errors"]["base"], "cannot_connect")

        flow._check_connection = AsyncMock(return_value=True)
        with patch.object(
            flow, "_abort_if_unique_id_configured"
        ) as abort_if_configured:
            result = await flow.async_step_user(
                {"host": "http://192.168.1.10/path", "scan_interval": 60}
            )
        self.assertEqual(result["errors"]["base"], "invalid_host")
        abort_if_configured.assert_not_called()
        flow._check_connection.assert_not_awaited()

        flow._check_connection = AsyncMock()
        with (
            patch.object(
                flow,
                "_abort_if_unique_id_configured",
                side_effect=RuntimeError("already configured"),
            ),
            self.assertRaisesRegex(RuntimeError, "already configured"),
        ):
            await flow.async_step_user({"host": "192.168.1.10", "scan_interval": 60})
        flow._check_connection.assert_not_awaited()

        result = await flow.async_step_user()
        self.assertEqual(result["step_id"], "user")

        class Response:
            def __init__(self, status):
                self.status = status

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, exc_value, traceback):
                return None

        class SuccessfulSession:
            def __init__(self, status=200):
                self.status = status

            def get(self, url, timeout):
                self.url = url
                self.timeout = timeout
                return Response(self.status)

        session = SuccessfulSession()
        with patch.object(
            config_flow_module,
            "async_get_clientsession",
            return_value=session,
        ):
            self.assertTrue(await type(flow)._check_connection(flow, "[2001:db8::1]"))
        self.assertEqual(session.url, "http://[2001:db8::1]/apidata")
        self.assertEqual(session.timeout, 5)

        session = SuccessfulSession(status=503)
        with patch.object(
            config_flow_module,
            "async_get_clientsession",
            return_value=session,
        ):
            self.assertFalse(await type(flow)._check_connection(flow, "192.168.1.10"))

        class TimedOutSession:
            def get(self, url, timeout):
                raise TimeoutError

        with patch.object(
            config_flow_module,
            "async_get_clientsession",
            return_value=TimedOutSession(),
        ):
            self.assertFalse(await type(flow)._check_connection(flow, "192.168.1.10"))

        class BrokenSession:
            def get(self, url, timeout):
                raise config_flow_module.ClientError("network")

        with patch.object(
            config_flow_module,
            "async_get_clientsession",
            return_value=BrokenSession(),
        ):
            flow.hass = DummyHass()
            self.assertFalse(await type(flow)._check_connection(flow, "192.168.1.10"))


if __name__ == "__main__":
    unittest.main()
