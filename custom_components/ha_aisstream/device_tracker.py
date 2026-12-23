from homeassistant.components.device_tracker import TrackerEntity
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN, EVENT_SHIP_UPDATE
from .sensor_ship import AISStreamShipSensor, SENSOR_TYPES


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]

    device_registry = dr.async_get(hass)

    entities = {}
    all_entities = []

    # Für jedes MMSI ein eigenes Schiffsgerät anlegen
    for mmsi in coordinator.mmsi_filter:
        slug = coordinator.mmsi_slugs[mmsi]

        device_registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, slug)},
            manufacturer="AISStream",
            name=coordinator.mmsi_names.get(mmsi, mmsi),
            model="Ship",
            via_device_id=coordinator.hub_device_id,
        )

        tracker = AISStreamShipTracker(coordinator, mmsi)
        entities[mmsi] = tracker
        all_entities.append(tracker)

        # Sensors für jedes Schiff
        for sensor_key in SENSOR_TYPES:
            all_entities.append(AISStreamShipSensor(coordinator, mmsi, sensor_key))

    async_add_entities(all_entities)

    @callback
    def handle_update(event):
        mmsi = event.data["mmsi"]
        ship = event.data["data"]

        if mmsi in entities:
            entities[mmsi].update_from_message(ship)

    entry.async_on_unload(hass.bus.async_listen(EVENT_SHIP_UPDATE, handle_update))


class AISStreamShipTracker(TrackerEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, mmsi):
        self.coordinator = coordinator
        self.mmsi = mmsi
        self.slug = coordinator.mmsi_slugs[mmsi]

        # Eindeutige ID
        self._attr_unique_id = f"aisstream_ship_{self.slug}"

        # Anzeigename
        self._attr_name = coordinator.mmsi_names.get(mmsi, mmsi)

        # WICHTIG: Entity-ID festlegen → verhindert doppelte Slugs
        self.entity_id = f"device_tracker.{self.slug}"

        self._lat = None
        self._lon = None

    @property
    def latitude(self):
        return self._lat

    @property
    def longitude(self):
        return self._lon

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self.slug)},
            "manufacturer": "AISStream",
            "name": self._attr_name,
            "model": "Ship",
            "via_device_id": self.coordinator.hub_device_id,
        }

    def update_from_message(self, ship):
        self._lat = ship.get("lat")
        self._lon = ship.get("lon")
        self.async_write_ha_state()

