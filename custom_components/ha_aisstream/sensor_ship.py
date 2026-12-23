from homeassistant.components.sensor import SensorEntity
from homeassistant.const import UnitOfSpeed, DEGREE
from .const import DOMAIN


SENSOR_TYPES = {
    "sog": {
        "name": "Speed Over Ground",
        "unit": UnitOfSpeed.KNOTS,
        "icon": "mdi:speedometer",
    },
    "cog": {
        "name": "Course Over Ground",
        "unit": DEGREE,
        "icon": "mdi:compass-outline",
    },
    "heading": {
        "name": "True Heading",
        "unit": DEGREE,
        "icon": "mdi:arrow-up-bold",
    },
    "nav_status": {
        "name": "Navigational Status",
        "unit": None,
        "icon": "mdi:anchor",
    },
    "timestamp": {
        "name": "Last AIS Timestamp",
        "unit": None,
        "icon": "mdi:clock-outline",
    },
}


class AISStreamShipSensor(SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, mmsi, sensor_key):
        self.coordinator = coordinator
        self.mmsi = mmsi
        self.slug = coordinator.mmsi_slugs[mmsi]
        self.sensor_key = sensor_key

        info = SENSOR_TYPES[sensor_key]

        self._attr_unique_id = f"aisstream_{self.slug}_{sensor_key}"
        self._attr_name = f"{coordinator.mmsi_names.get(mmsi, mmsi)} {info['name']}"
        self._attr_icon = info["icon"]
        self._attr_native_unit_of_measurement = info["unit"]

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self.slug)},
            "manufacturer": "AISStream",
            "name": self.coordinator.mmsi_names.get(self.mmsi, self.mmsi),
            "model": "Ship",
            "via_device_id": self.coordinator.hub_device_id,
        }

    @property
    def native_value(self):
        ship = self.coordinator.ships_received.get(self.mmsi)
        if not ship:
            return None
        return ship.get(self.sensor_key)

