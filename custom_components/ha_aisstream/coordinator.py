import logging

from homeassistant.const import CONF_API_KEY

from .const import (
    CONF_BOUNDING_BOX,
    CONF_MMSI_LIST,
    CONF_DEBUG,
    CONF_SOURCE,
    EVENT_SHIP_UPDATE,
    SOURCE_AISSTREAM,
    SOURCE_URLS,
)
from .utils import parse_mmsi, parse_mmsi_with_names, slugify
from .websocket_client import AISStreamWebSocketClient

_LOGGER = logging.getLogger(__name__)

HEADING_NOT_AVAILABLE = 511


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

    async def async_start(self):
        self.ws.start()

    async def async_stop(self):
        await self.ws.stop()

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
            heading = pr.get("TrueHeading")

            self.ships_received[mmsi] = {
                "lat": lat,
                "lon": lon,
                "timestamp": ts,
                "sog": pr.get("Sog"),
                "cog": pr.get("Cog"),
                # AIS sendet 511, wenn kein Heading verfügbar ist
                "heading": None if heading == HEADING_NOT_AVAILABLE else heading,
                "nav_status": pr.get("NavigationalStatus"),
            }

            self.hass.bus.async_fire(
                EVENT_SHIP_UPDATE,
                {"mmsi": mmsi, "data": self.ships_received[mmsi]},
            )

        except Exception as e:
            _LOGGER.error("AISStream handle_message error: %s", e)

