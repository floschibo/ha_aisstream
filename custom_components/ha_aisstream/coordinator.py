import logging

from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.storage import Store

from .const import (
    CONF_BOUNDING_BOX,
    CONF_MMSI_LIST,
    CONF_DEBUG,
    CONF_SOURCE,
    DOMAIN,
    EVENT_SHIP_UPDATE,
    SOURCE_AISSTREAM,
    SOURCE_URLS,
)
from .utils import parse_mmsi, parse_mmsi_with_names, slugify
from .websocket_client import AISStreamWebSocketClient

_LOGGER = logging.getLogger(__name__)

# AIS-Werte für "nicht verfügbar"
SOG_NOT_AVAILABLE = 102.3
COG_NOT_AVAILABLE = 360
HEADING_NOT_AVAILABLE = 511

STORAGE_VERSION = 1
SAVE_DELAY = 60


def ship_store(hass, entry):
    """Speicher für die letzten bekannten Schiffsdaten."""
    return Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}")


def _value(value, not_available):
    return None if value == not_available else value


class AISStreamCoordinator:
    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry

        # Werte aus dem Optionen-Dialog haben Vorrang vor der Ersteinrichtung
        config = {**entry.data, **entry.options}
        # Einträge von vor 2.3.0 haben keine Quelle und nutzen aisstream.io
        self.url = SOURCE_URLS[config.get(CONF_SOURCE, SOURCE_AISSTREAM)]
        self.api_key = config.get(CONF_API_KEY)
        self.bounding_box_raw = config.get(CONF_BOUNDING_BOX)
        self.mmsi_raw = config.get(CONF_MMSI_LIST)

        self.mmsi_filter = parse_mmsi(self.mmsi_raw or "")
        self.mmsi_names = parse_mmsi_with_names(self.mmsi_raw or "")

        # Slugs erzeugen
        self.mmsi_slugs = {
            mmsi: slugify(name)
            for mmsi, name in self.mmsi_names.items()
        }

        # Wird in async_setup_entry gesetzt, sobald das Hub-Gerät registriert ist
        self.hub_device_id = None

        self.connected = False
        self.error_count = 0
        self.ships_received = {}
        self._store = ship_store(hass, entry)

        # Debug kommt NUR aus entry.options
        self.debug = entry.options.get(CONF_DEBUG, False)

        self.ws = AISStreamWebSocketClient(
            self,
            self.build_subscription,
        )

    def get_bounding_box(self):
        if not self.bounding_box_raw:
            return None
        try:
            parts = [float(x.strip()) for x in self.bounding_box_raw.split(",")]
            if len(parts) != 4:
                return None
            min_lon, min_lat, max_lon, max_lat = parts
            return [[min_lat, min_lon], [max_lat, max_lon]]
        except Exception:
            return None

    def build_subscription(self):
        bbox = self.get_bounding_box()
        return {
            "APIKey": self.api_key,
            "BoundingBoxes": [bbox] if bbox else [],
            "FiltersShipMMSI": list(self.mmsi_filter),
            "FilterMessageTypes": ["PositionReport"],
        }

    async def async_load(self):
        """Letzte bekannte Schiffsdaten von vor dem Neustart laden."""
        stored = await self._store.async_load() or {}
        self.ships_received = {
            mmsi: ship for mmsi, ship in stored.items() if mmsi in self.mmsi_filter
        }

    async def async_start(self):
        self.ws.start()

    async def async_stop(self):
        await self.ws.stop()
        await self._store.async_save(self.ships_received)

    def handle_message(self, data):
        try:
            meta = data.get("MetaData", {})
            pr = data.get("Message", {}).get("PositionReport", {})

            mmsi = str(meta.get("MMSI"))
            if not mmsi or not mmsi.isdigit():
                return

            lat = meta.get("latitude")
            lon = meta.get("longitude")
            ts = meta.get("time_utc")

            self.ships_received[mmsi] = {
                "lat": lat,
                "lon": lon,
                "timestamp": ts,
                "sog": _value(pr.get("Sog"), SOG_NOT_AVAILABLE),
                "cog": _value(pr.get("Cog"), COG_NOT_AVAILABLE),
                "heading": _value(pr.get("TrueHeading"), HEADING_NOT_AVAILABLE),
                "nav_status": pr.get("NavigationalStatus"),
            }

            self._store.async_delay_save(lambda: self.ships_received, SAVE_DELAY)

            self.hass.bus.async_fire(
                EVENT_SHIP_UPDATE,
                {"mmsi": mmsi, "data": self.ships_received[mmsi]},
            )

        except Exception as e:
            _LOGGER.error("AISStream handle_message error: %s", e)

