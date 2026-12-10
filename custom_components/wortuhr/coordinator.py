"""Data update coordinator for the Wortuhr integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

if TYPE_CHECKING:
    from aiohttp import ClientSession

_LOGGER = logging.getLogger(__name__)


class WortuhrCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch data from a Wortuhr device."""

    def __init__(
        self,
        hass: HomeAssistant,
        session: ClientSession,
        host: str,
        scan_interval: int,
    ) -> None:
        """Initialize the coordinator."""
        self._session = session
        self._host = host
        super().__init__(
            hass,
            _LOGGER,
            name=f"Wortuhr {host} API",
            update_method=self._async_update_data,
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the latest API data."""
        try:
            async with self._session.get(
                f"http://{self._host}/apidata",
                timeout=10,
            ) as response:
                if response.status != 200:
                    raise UpdateFailed(f"Fehler beim Abruf der API: {response.status}")
                return await response.json()
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Kommunikationsfehler mit der Wortuhr: {err}") from err
