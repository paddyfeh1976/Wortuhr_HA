import sys
import types
import unittest
import unittest.mock
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch


def _install_homeassistant_stubs() -> None:
    sys.modules.setdefault(
        "homeassistant",
        types.ModuleType("homeassistant"),
    )

    const = sys.modules.setdefault(
        "homeassistant.const",
        types.ModuleType("homeassistant.const"),
    )
    const.CONF_HOST = "host"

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

    sys.modules.setdefault(
        "homeassistant.helpers",
        types.ModuleType("homeassistant.helpers"),
    )
    aiohttp_client = sys.modules.setdefault(
        "homeassistant.helpers.aiohttp_client",
        types.ModuleType("homeassistant.helpers.aiohttp_client"),
    )
    aiohttp_client.async_get_clientsession = lambda hass: object()


_install_homeassistant_stubs()


class _DummyServiceRegistry:
    def __init__(self):
        self.callbacks = []

    def has_service(self, domain, service):
        return False

    def async_register(self, domain, service, callback):
        self.callbacks.append((domain, service, callback))


class BackgroundColorServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_normalizes_hash_and_lowercase(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_set_background_color(
                object(),
                "192.168.1.10",
                "#1a00bc",
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/BackgroundColor?bgcolor=1A00BC",
        )

    async def test_rejects_invalid_hex_values(self):
        from custom_components.wortuhr import services

        invalid_values = ("", "#123", "#12345G", "#1234567", "GGGGGG")
        for value in invalid_values:
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(ValueError, "six-digit RGB hex"),
            ):
                await services.async_set_background_color(
                    object(),
                    "192.168.1.10",
                    value,
                )


class ServiceURLTests(unittest.IsolatedAsyncioTestCase):
    async def test_set_settings_uses_single_commit_request(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_set_settings(
                object(),
                "192.168.1.10",
                {"ab": 0, "br": 30},
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/commitSettings?ab=0&br=30",
        )

    async def test_request_propagates_http_error(self):
        from custom_components.wortuhr import services

        class Response:
            def raise_for_status(self):
                raise RuntimeError("http error")

        class ResponseContext:
            async def __aenter__(self):
                return Response()

            async def __aexit__(self, exc_type, exc, tb):
                return False

        class Session:
            def get(self, url, timeout):
                return ResponseContext()

        with (
            patch.object(
                services,
                "async_get_clientsession",
                return_value=Session(),
            ),
            self.assertRaisesRegex(RuntimeError, "http error"),
        ):
            await services.request(object(), "http://192.168.1.10/test")

    async def test_show_event_play_audio_and_mp3_reset_urls(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            await services.async_show_event(
                object(),
                "192.168.1.10",
                "Event",
                5,
                "AUGE",
                "HERZ",
                audio=2,
            )
            await services.async_play_audio(
                object(),
                "192.168.1.10",
                10,
                volume=50,
            )
            await services.async_mp3_reset(
                object(),
                "192.168.1.10",
            )

        self.assertEqual(request.await_count, 3)

    async def test_request_reads_response_text(self):
        from custom_components.wortuhr import services

        class Response:
            def raise_for_status(self):
                return None

            async def text(self):
                return "response"

        class ResponseContext:
            async def __aenter__(self):
                return Response()

            async def __aexit__(self, exc_type, exc, tb):
                return False

        class Session:
            def get(self, url, timeout):
                return ResponseContext()

        hass = object()
        with patch.object(
            services,
            "async_get_clientsession",
            return_value=Session(),
        ):
            result = await services.request(hass, "http://192.168.1.10/test")

        self.assertEqual(result, "response")

    async def test_build_url_filters_empty_parameters(self):
        from custom_components.wortuhr import services

        url = services._build_url(
            "192.168.1.10",
            "commitSettings",
            {"bgce": 2, "empty": None, "text": ""},
        )

        self.assertEqual(
            url,
            "http://192.168.1.10/commitSettings?bgce=2",
        )

    async def test_set_setting_uses_commit_settings_endpoint(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_set_setting(
                object(),
                "192.168.1.10",
                "bgce",
                0,
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/commitSettings?bgce=0",
        )

    async def test_set_mode_uses_control_endpoint(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_set_mode(
                object(),
                "192.168.1.10",
                16,
                sound=True,
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/control?mode=16&sound=1",
        )

    async def test_show_text_url_encodes_all_parameters(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_show_text(
                object(),
                "192.168.1.10",
                "Hallo Welt",
                5,
                buzzer=1,
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/showText?buzzer=1&color=5&text=Hallo+Welt",
        )

    async def test_reboot_uses_reboot_endpoint(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_reboot(
                object(),
                "192.168.1.10",
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/reboot",
        )

    async def test_wifi_reset_uses_wifi_reset_endpoint(self):
        from custom_components.wortuhr import services

        with patch.object(
            services,
            "request",
            new=AsyncMock(return_value="ok"),
        ) as request:
            result = await services.async_wifi_reset(
                object(),
                "192.168.1.10",
            )

        self.assertEqual(result, "ok")
        request.assert_awaited_once_with(
            unittest.mock.ANY,
            "http://192.168.1.10/wifireset",
        )


class HostResolutionTests(unittest.TestCase):
    def test_host_prefers_explicit_service_call_host(self):
        from custom_components.wortuhr import services

        call = unittest.mock.Mock(data={"host": "192.168.1.20"})
        hass = unittest.mock.Mock()

        host = services._get_host(hass, call)

        self.assertEqual(host, "192.168.1.20")

    def test_host_uses_first_loaded_entry(self):
        from custom_components.wortuhr import services

        call = unittest.mock.Mock(data={})
        hass = unittest.mock.Mock()
        hass.config_entries.async_entries.return_value = [
            SimpleNamespace(data={"host": "unloaded"}),
            SimpleNamespace(
                data={"host": "192.168.1.30"},
                runtime_data=object(),
            ),
        ]

        host = services._get_host(hass, call)

        self.assertEqual(host, "192.168.1.30")

    def test_host_falls_back_to_default(self):
        from custom_components.wortuhr import services

        call = unittest.mock.Mock(data={})
        hass = unittest.mock.Mock()
        hass.config_entries.async_entries.return_value = [
            SimpleNamespace(data={"host": "unloaded"})
        ]

        host = services._get_host(hass, call)

        self.assertEqual(host, services.DEFAULT_HOST)


class RegisteredServiceCallbackTests(unittest.IsolatedAsyncioTestCase):
    async def test_existing_services_skip_registration(self):
        from custom_components.wortuhr import services

        class Registry(_DummyServiceRegistry):
            def has_service(self, domain, service):
                return True

        hass = SimpleNamespace(data={}, services=Registry())

        await services.async_setup_services(hass)

        self.assertEqual(hass.services.callbacks, [])

    async def test_registered_service_callbacks_delegate_to_helpers(self):
        from custom_components.wortuhr import services

        hass = SimpleNamespace(
            services=_DummyServiceRegistry(),
            config_entries=SimpleNamespace(async_entries=lambda domain: []),
        )

        await services.async_setup_services(hass)

        callbacks = {
            (domain, service): callback
            for domain, service, callback in hass.services.callbacks
        }

        with (
            patch.object(
                services,
                "async_show_text",
                new=AsyncMock(),
            ) as show_text,
            patch.object(
                services,
                "async_show_event",
                new=AsyncMock(),
            ) as show_event,
            patch.object(
                services,
                "async_play_audio",
                new=AsyncMock(),
            ) as play_audio,
            patch.object(
                services,
                "async_set_mode",
                new=AsyncMock(),
            ) as set_mode,
            patch.object(
                services,
                "async_reboot",
                new=AsyncMock(),
            ) as reboot,
            patch.object(
                services,
                "async_wifi_reset",
                new=AsyncMock(),
            ) as wifi_reset,
            patch.object(
                services,
                "async_mp3_reset",
                new=AsyncMock(),
            ) as mp3_reset,
        ):
            await callbacks[("wortuhr", "show_text")](
                SimpleNamespace(data={"text": "Hallo", "color": 5, "buzzer": 1})
            )
            await callbacks[("wortuhr", "show_event")](
                SimpleNamespace(
                    data={
                        "text": "Event",
                        "rgb_color": [255, 0, 0],
                        "preani": "AUGE",
                        "postani": "HERZ",
                        "audio": 2,
                    }
                )
            )
            await callbacks[("wortuhr", "play_audio")](
                SimpleNamespace(data={"soundfile": 10, "volume": 50})
            )
            await callbacks[("wortuhr", "set_mode")](
                SimpleNamespace(data={"mode": 3, "sound": True})
            )
            await callbacks[("wortuhr", "reboot")](SimpleNamespace(data={}))
            await callbacks[("wortuhr", "wifi_reset")](SimpleNamespace(data={}))
            await callbacks[("wortuhr", "mp3_reset")](SimpleNamespace(data={}))
            await callbacks[("notify", "wortuhr")](
                SimpleNamespace(data={"text": "Text", "color": 4, "buzzer": 1})
            )

        show_text.assert_awaited()
        show_event.assert_awaited_once()
        play_audio.assert_awaited_once()
        set_mode.assert_awaited_once()
        reboot.assert_awaited_once()
        wifi_reset.assert_awaited_once()
        mp3_reset.assert_awaited_once()


if __name__ == "__main__":
    unittest.main()
