import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Any


@dataclass
class Event:
    type: str
    payload: dict[str, Any]


class EventBus:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[Event] = asyncio.Queue()

    async def publish(self, event_type: str, **payload: Any) -> None:
        await self._queue.put(Event(type=event_type, payload=payload))

    async def stream(self) -> AsyncIterator[Event]:
        while True:
            yield await self._queue.get()

