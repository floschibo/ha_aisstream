import threading
import asyncio
import json
import logging
import ssl
import websockets

_LOGGER = logging.getLogger(__name__)


class AISStreamWebSocketClient:
    def __init__(self, coordinator, subscription_builder, debug=False):
        self.coordinator = coordinator
        self._build_subscription = subscription_builder
        self._debug = debug

        self._thread = None
        self._stop_event = threading.Event()
        self._running = False

        self._queue = asyncio.Queue()

    async def start(self):
        self._running = True
        self._stop_event.clear()

        self._thread = threading.Thread(target=self._thread_main, daemon=True)
        self._thread.start()

        asyncio.create_task(self._queue_consumer())

    async def stop(self):
        self._running = False
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _thread_main(self):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._run_ws_loop())
        loop.close()

    async def _run_ws_loop(self):
        url = "wss://stream.aisstream.io/v0/stream"
        backoff = 1

        while not self._stop_event.is_set():
            try:
                ssl_context = ssl.create_default_context()

                _LOGGER.info("AISStream: Connecting WebSocket...")

                async with websockets.connect(url, ssl=ssl_context) as ws:
                    _LOGGER.info("AISStream: Connected")
                    self._put({"type": "connected"})

                    sub = self._build_subscription()
                    await ws.send(json.dumps(sub))
                    _LOGGER.info("AISStream: Subscription sent")

                    backoff = 1

                    async for msg in ws:
                        if self._stop_event.is_set():
                            break
                        self._put({"type": "message", "data": msg})

            except Exception as e:
                _LOGGER.error("AISStream WebSocket error: %s", e)
                self._put({"type": "disconnected"})
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30)

        _LOGGER.info("AISStream: Thread loop stopped")

    def _put(self, item):
        try:
            loop = asyncio.get_event_loop()
            loop.call_soon_threadsafe(self._queue.put_nowait, item)
        except RuntimeError:
            pass

    async def _queue_consumer(self):
        while self._running:
            item = await self._queue.get()

            if item["type"] == "connected":
                self.coordinator.connected = True

            elif item["type"] == "disconnected":
                self.coordinator.connected = False
                self.coordinator.error_count += 1

            elif item["type"] == "message":
                raw = item["data"]

                try:
                    if isinstance(raw, (bytes, bytearray, memoryview)):
                        text = raw.decode("utf-8")
                    else:
                        text = raw
                except Exception:
                    continue

                try:
                    data = json.loads(text)
                except Exception:
                    continue

                self.coordinator.handle_message(data)

