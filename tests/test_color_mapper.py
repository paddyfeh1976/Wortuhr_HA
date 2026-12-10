import sys
import types
import unittest


def _install_homeassistant_stubs() -> None:
    sys.modules.setdefault(
        "homeassistant",
        types.ModuleType("homeassistant"),
    )

    const = types.ModuleType("homeassistant.const")
    const.CONF_HOST = "host"
    const.CONF_SCAN_INTERVAL = "scan_interval"

    class Platform:
        BUTTON = "button"
        SELECT = "select"
        TEXT = "text"
        SWITCH = "switch"
        LIGHT = "light"
        SENSOR = "sensor"
        NOTIFY = "notify"

    const.Platform = Platform

    config_entries = types.ModuleType("homeassistant.config_entries")

    class ConfigEntry:
        @classmethod
        def __class_getitem__(cls, item):
            return cls

    config_entries.ConfigEntry = ConfigEntry

    core = types.ModuleType("homeassistant.core")

    class HomeAssistant:
        pass

    class ServiceCall:
        def __init__(self, data=None):
            self.data = data or {}

    core.HomeAssistant = HomeAssistant
    core.ServiceCall = ServiceCall

    helpers = sys.modules.setdefault(
        "homeassistant.helpers",
        types.ModuleType("homeassistant.helpers"),
    )
    aiohttp_client = types.ModuleType("homeassistant.helpers.aiohttp_client")
    aiohttp_client.async_get_clientsession = lambda hass: object()

    update_coordinator = types.ModuleType("homeassistant.helpers.update_coordinator")

    class DataUpdateCoordinator:
        @classmethod
        def __class_getitem__(cls, item):
            return cls

        def __init__(self, *args, **kwargs):
            pass

        async def async_config_entry_first_refresh(self):
            return None

    class UpdateFailed(Exception):
        pass

    update_coordinator.DataUpdateCoordinator = DataUpdateCoordinator
    update_coordinator.UpdateFailed = UpdateFailed

    sys.modules.setdefault("homeassistant.const", const)
    sys.modules.setdefault("homeassistant.config_entries", config_entries)
    sys.modules.setdefault("homeassistant.core", core)
    sys.modules.setdefault("homeassistant.helpers", helpers)
    sys.modules.setdefault("homeassistant.helpers.aiohttp_client", aiohttp_client)
    sys.modules.setdefault(
        "homeassistant.helpers.update_coordinator",
        update_coordinator,
    )


_install_homeassistant_stubs()

from custom_components.wortuhr.color_mapper import WortuhrColorMapper


class WortuhrColorMapperTests(unittest.TestCase):
    def test_rgb_distance_matches_identical_colors(self):
        distance = WortuhrColorMapper.rgb_distance(
            (255, 128, 0),
            (255, 128, 0),
        )

        self.assertEqual(distance, 0)

    def test_rgb_distance_calculates_euclidean_distance(self):
        distance = WortuhrColorMapper.rgb_distance((0, 0, 0), (3, 4, 0))

        self.assertEqual(distance, 5)

    def test_exact_primary_colors_are_mapped_by_name_and_id(self):
        cases = (
            ((255, 255, 255), "Weiß", 0),
            ((255, 0, 0), "Rot", 1),
            ((0, 255, 0), "Grün", 9),
            ((0, 0, 255), "Blau", 17),
        )

        for rgb, expected_name, expected_id in cases:
            with self.subTest(rgb=rgb):
                name, color_id, matched_rgb = WortuhrColorMapper.find_closest_color(rgb)

                self.assertEqual(name, expected_name)
                self.assertEqual(color_id, expected_id)
                self.assertEqual(matched_rgb, rgb)

    def test_arbitrary_color_returns_known_reference_rgb(self):
        name, color_id, matched_rgb = WortuhrColorMapper.find_closest_color(
            (250, 130, 4)
        )

        self.assertEqual(name, "Orange")
        self.assertEqual(color_id, 4)
        self.assertEqual(matched_rgb, (255, 165, 0))

    def test_extra_reference_name_not_in_options_is_skipped(self):
        from custom_components.wortuhr import color_mapper

        original = color_mapper.RGB_REFERENCE.copy()
        color_mapper.RGB_REFERENCE["Nicht vorhanden"] = (1, 1, 1)
        try:
            name, color_id, matched_rgb = WortuhrColorMapper.find_closest_color(
                (255, 255, 255)
            )
        finally:
            color_mapper.RGB_REFERENCE.clear()
            color_mapper.RGB_REFERENCE.update(original)

        self.assertEqual(name, "Weiß")
        self.assertEqual(color_id, 0)
        self.assertEqual(matched_rgb, (255, 255, 255))


if __name__ == "__main__":
    unittest.main()
