import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN
from .coordinator import AISStreamCoordinator, ship_store
from .sensor_ship import SENSOR_TYPES

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.DEVICE_TRACKER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up AISStream from a config entry."""

    coordinator = AISStreamCoordinator(hass, entry)
    await coordinator.async_load()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {"coordinator": coordinator}

    # EINZIGES, STABILES Gerät registrieren
    device_registry = dr.async_get(hass)
    hub_device = device_registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, "aisstream_hub")},  # <- WICHTIG: bleibt immer gleich
        manufacturer="AISStream",
        name="AISStream Hub",
        model="AISStream WebSocket Client",
    )
    coordinator.hub_device_id = hub_device.id

    _remove_old_ship_sensors(hass, entry)

    # Erst die Plattformen, damit keine Position vor dem ersten Listener eintrifft
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_start()

    return True


def _remove_old_ship_sensors(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Bis 2.3.0 lagen die Schiffssensoren in der Domain device_tracker."""
    registry = er.async_get(hass)
    suffixes = tuple(f"_{key}" for key in SENSOR_TYPES)

    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if (
            entity.domain == Platform.DEVICE_TRACKER
            and not entity.unique_id.startswith("aisstream_ship_")
            and entity.unique_id.endswith(suffixes)
        ):
            registry.async_remove(entity.entity_id)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Delete the stored ship data together with the config entry."""
    await ship_store(hass, entry).async_remove()


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload AISStream config entry."""

    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False

    data = hass.data[DOMAIN].pop(entry.entry_id)
    await data["coordinator"].async_stop()

    return True

