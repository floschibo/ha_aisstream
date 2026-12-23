import asyncio
import json
import logging

from websockets.asyncio.client import connect

from homeassistant.util.ssl import client_context

_LOGGER = logging.getLogger(__name__)

MIN_BACKOFF = 1
# Open Waters sperrt Clients, die zu oft neu verbinden
MAX_BACKOFF = 300


class AISStreamWebSocketClient:
    def __init__(self, coordinator, subscription_builder):
        self.coordinator = coordinator
        self._build_subscription = subscription_builder
        self._task = None

    def start(self):
        self._task = self.coordinator.entry.async_create_background_task(
            self.coordinator.hass, self._run(), "ha_aisstream websocket"
        )

    async def stop(self):
        if self._task is None:
            return
        self._task.cancel()
        await asyncio.gather(self._task, return_exceptions=True)
        self._task = None
        self.coordinator.connected = False

    async def _run(self):
        backoff = MIN_BACKOFF

        while True:
            try:
                _LOGGER.info("AISStream: Connecting WebSocket...")

                async with connect(self.coordinator.url, ssl=client_context()) as ws:
                    await ws.send(json.dumps(self._build_subscription()))
                    self.coordinator.connected = True
                    _LOGGER.info("AISStream: Connected, subscription sent")

                    async for raw in ws:
                        if self._handle_raw(raw):
                            # Erst echte Daten belegen eine funktionierende Verbindung
                            backoff = MIN_BACKOFF

                # Auch ein regulär geschlossener Stream ist ein Verbindungsabbruch
                _LOGGER.warning(
                    "AISStream: Server closed the connection, retry in %s s", backoff
                )
            except Exception as e:
                _LOGGER.error(
                    "AISStream WebSocket error: %s, retry in %s s", e, backoff
                )

            self.coordinator.connected = False
            self.coordinator.error_count += 1
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, MAX_BACKOFF)

    def _handle_raw(self, raw):
        """Nachricht verarbeiten. True, wenn sie AIS-Daten enthielt."""
        try:
            data = json.loads(raw)
        except ValueError:
            _LOGGER.debug("AISStream: Ignoring invalid message")
            return False

        if "error" in data:
            _LOGGER.error("AISStream: Server reported an error: %s", data["error"])
            return False

        # Open Waters bestätigt das Abonnement mit einer eigenen Nachricht ohne AIS-Daten
        if data.get("MessageType") == "SubscriptionConfirmation":
            return False

        self.coordinator.handle_message(data)
        return True
