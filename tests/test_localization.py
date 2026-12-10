import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION = ROOT / "custom_components" / "wortuhr"


class LocalizationTests(unittest.TestCase):
    def test_strings_and_german_translation_are_valid_json(self):
        strings = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
        german = json.loads(
            (INTEGRATION / "translations" / "de.json").read_text(encoding="utf-8")
        )

        self.assertIn("entity", strings)
        self.assertIn("services", strings)
        self.assertIn("entity", german)
        self.assertIn("services", german)

    def test_entity_translation_keys_exist_in_strings(self):
        strings = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
        german = json.loads(
            (INTEGRATION / "translations" / "de.json").read_text(encoding="utf-8")
        )

        for platform in (
            "button",
            "light",
            "notify",
            "select",
            "sensor",
            "switch",
            "text",
        ):
            self.assertIn(platform, strings["entity"])
            self.assertIn(platform, german["entity"])

    def test_service_names_exist_in_both_languages(self):
        strings = json.loads((INTEGRATION / "strings.json").read_text(encoding="utf-8"))
        german = json.loads(
            (INTEGRATION / "translations" / "de.json").read_text(encoding="utf-8")
        )

        for service in (
            "show_text",
            "show_event",
            "play_audio",
            "set_mode",
            "reboot",
            "wifi_reset",
            "mp3_reset",
        ):
            self.assertIn(service, strings["services"])
            self.assertIn(service, german["services"])

    def test_python_entity_names_are_no_longer_hardcoded(self):
        hardcoded_names = []
        for path in (INTEGRATION).glob("*.py"):
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8").splitlines(),
                start=1,
            ):
                if "_attr_name =" in line:
                    hardcoded_names.append(f"{path.name}:{line_number}")

        self.assertEqual(hardcoded_names, [])


if __name__ == "__main__":
    unittest.main()
