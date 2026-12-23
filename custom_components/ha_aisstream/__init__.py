import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN
from .coordinator import AISStreamCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.DEVICE_TRACKER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up AISStream from a config entry."""

    coordinator = AISStreamCoordinator(hass, entry)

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

    await coordinator.async_start()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload AISStream config entry."""

    data = hass.data[DOMAIN].pop(entry.entry_id, None)

    if data and "coordinator" in data:
        await data["coordinator"].async_stop()

    await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    return True

