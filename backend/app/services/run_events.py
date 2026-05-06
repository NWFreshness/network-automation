import asyncio
from collections import defaultdict
from collections.abc import AsyncGenerator


class RunEventBus:
    def __init__(self) -> None:
        self._queues: dict[int, list[asyncio.Queue[str]]] = defaultdict(list)

    async def publish(self, run_id: int, message: str) -> None:
        for queue in self._queues[run_id]:
            await queue.put(message)

    async def subscribe(self, run_id: int) -> AsyncGenerator[str, None]:
        queue: asyncio.Queue[str] = asyncio.Queue()
        self._queues[run_id].append(queue)
        try:
            while True:
                yield await queue.get()
        finally:
            self._queues[run_id].remove(queue)


run_event_bus = RunEventBus()
