"""In-process pub/sub for run lifecycle events streamed to the frontend over SSE."""

import asyncio
from collections import defaultdict
from collections.abc import AsyncGenerator


SUBSCRIBER_QUEUE_MAXSIZE = 256


class RunEventBus:
    def __init__(self) -> None:
        self._queues: dict[int, list[asyncio.Queue[str]]] = defaultdict(list)

    async def publish(self, run_id: int, message: str) -> None:
        for queue in self._queues.get(run_id, []):
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                continue

    async def subscribe(self, run_id: int) -> AsyncGenerator[str, None]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=SUBSCRIBER_QUEUE_MAXSIZE)
        self._queues[run_id].append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues[run_id].remove(queue)
            if not self._queues[run_id]:
                del self._queues[run_id]


run_event_bus = RunEventBus()
