DOMAIN = "ha_aisstream"

CONF_API_KEY = "api_key"
CONF_BOUNDING_BOX = "bounding_box"
CONF_MMSI_LIST = "mmsi_list"
CONF_DEBUG = "debug"
CONF_SOURCE = "source"

SOURCE_AISSTREAM = "aisstream"
SOURCE_OPEN_WATERS = "open_waters"

SOURCE_NAMES = {
    SOURCE_OPEN_WATERS: "Open Waters",
    SOURCE_AISSTREAM: "aisstream.io (bis 31.12.2026)",
}

# Beide Dienste sprechen dasselbe Protokoll
SOURCE_URLS = {
    SOURCE_AISSTREAM: "wss://stream.aisstream.io/v0/stream",
    SOURCE_OPEN_WATERS: "wss://ais.openwaters.io/v0/stream",
}

EVENT_SHIP_UPDATE = f"{DOMAIN}_ship_update"

