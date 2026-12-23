from homeassistant import config_entries
import voluptuous as vol

from .const import (
    DOMAIN,
    CONF_API_KEY,
    CONF_BOUNDING_BOX,
    CONF_MMSI_LIST,
    CONF_DEBUG,
    CONF_SOURCE,
    SOURCE_AISSTREAM,
    SOURCE_NAMES,
    SOURCE_OPEN_WATERS,
)


class AISStreamConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Initial setup flow."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            # Alles in data speichern
            return self.async_create_entry(
                title="AISStream",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE, default=SOURCE_OPEN_WATERS): vol.In(
                    SOURCE_NAMES
                ),
                vol.Required(CONF_API_KEY): str,
                vol.Required(CONF_BOUNDING_BOX): str,
                vol.Required(CONF_MMSI_LIST): str,
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    def async_get_options_flow(config_entry):
        return AISStreamOptionsFlowHandler(config_entry)


class AISStreamOptionsFlowHandler(config_entries.OptionsFlowWithReload):
    """Options flow, lädt die Integration bei Änderungen neu."""

    def __init__(self, config_entry):
        self.entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            # Speichere Optionen
            return self.async_create_entry(title="", data=user_input)

        # Werte aus data + options zusammenführen
        current = {**self.entry.data, **self.entry.options}

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SOURCE, default=current.get(CONF_SOURCE, SOURCE_AISSTREAM)
                ): vol.In(SOURCE_NAMES),
                vol.Optional(CONF_API_KEY, default=current.get(CONF_API_KEY)): str,
                vol.Optional(CONF_BOUNDING_BOX, default=current.get(CONF_BOUNDING_BOX)): str,
                vol.Optional(CONF_MMSI_LIST, default=current.get(CONF_MMSI_LIST)): str,
                vol.Optional(CONF_DEBUG, default=current.get(CONF_DEBUG, False)): bool,
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)

