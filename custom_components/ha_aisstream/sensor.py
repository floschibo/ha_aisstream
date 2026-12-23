from homeassistant.components.sensor import SensorEntity
from .const import DOMAIN
from .sensor_ship import AISStreamShipSensor, SENSOR_TYPES


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]

    sensors = [
        AISStreamConnectionSensor(coordinator),
        AISStreamErrorSensor(coordinator),
    ]

    if coordinator.debug:
        sensors.append(AISStreamDebugSensor(coordinator))

    for mmsi in coordinator.mmsi_filter:
        for sensor_key in SENSOR_TYPES:
            sensors.append(AISStreamShipSensor(coordinator, mmsi, sensor_key))

    async_add_entities(sensors)


class AISStreamBaseSensor(SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator):
        self.coordinator = coordinator

        # WICHTIG: Diese Sensoren hängen am Hub, erzeugen KEIN eigenes Gerät
        self._attr_device_info = {
            "identifiers": {(DOMAIN, "aisstream_hub")},
            "manufacturer": "AISStream",
            "name": "AISStream Hub",
            "model": "AISStream WebSocket Client",
        }


class AISStreamConnectionSensor(AISStreamBaseSensor):
    _attr_name = "AISStream Connection"
    _attr_unique_id = "aisstream_connection"

    @property
    def native_value(self):
        return "connected" if self.coordinator.connected else "disconnected"


class AISStreamErrorSensor(AISStreamBaseSensor):
    _attr_name = "AISStream Errors"
    _attr_unique_id = "aisstream_errors"

    @property
    def native_value(self):
        return self.coordinator.error_count


class AISStreamDebugSensor(AISStreamBaseSensor):
    _attr_name = "AISStream Debug"
    _attr_unique_id = "aisstream_debug"

    @property
    def extra_state_attributes(self):
        return {
            "mmsi_filter": self.coordinator.mmsi_filter,
            "ships_received": self.coordinator.ships_received,
            "connected": self.coordinator.connected,
        }

