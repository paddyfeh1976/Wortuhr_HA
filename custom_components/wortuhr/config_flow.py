import ipaddress
import re
from urllib.parse import urlsplit

import voluptuous as vol
from aiohttp import ClientError
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN


def _normalize_host(host: str) -> str | None:
    """Validate and normalize an IP address or hostname, with an optional port."""
    host = host.strip()
    if not host or any(char in host for char in "/?#@"):
        return None

    if ":" in host and not host.startswith("["):
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            pass
        else:
            if address.version == 6:
                host = f"[{address}]"

    try:
        parsed = urlsplit(f"//{host}")
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        return None

    if (
        not hostname
        or parsed.path
        or parsed.netloc.endswith(":")
        or (port is not None and port == 0)
    ):
        return None

    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        hostname = hostname.rstrip(".").lower()
        if not hostname or len(hostname) > 253:
            return None
        if any(
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in hostname.split(".")
        ):
            return None
    else:
        hostname = f"[{address}]" if address.version == 6 else str(address)

    return f"{hostname}:{port}" if port is not None else hostname


class WortuhrConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Wortuhr."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            host = _normalize_host(user_input[CONF_HOST])
            if host is not None:
                await self.async_set_unique_id(host)
                self._abort_if_unique_id_configured()

            if host is None:
                errors["base"] = "invalid_host"
            elif not await self._check_connection(host):
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=f"Wortuhr ({host})",
                    data={
                        CONF_HOST: host,
                        CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                    },
                )

        data_schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default="192.168.178.79"): str,
                vol.Required(CONF_SCAN_INTERVAL, default=60): vol.All(
                    vol.Coerce(int), vol.Range(min=5, max=3600)
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )

    async def _check_connection(self, host: str) -> bool:
        """Check the connection to the Wortuhr."""
        try:
            session = async_get_clientsession(self.hass)
            async with session.get(f"http://{host}/apidata", timeout=5) as response:
                return response.status == 200
        except (ClientError, TimeoutError):
            return False
