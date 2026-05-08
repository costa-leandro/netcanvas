from collections import defaultdict
from collections.abc import Callable, Coroutine
from typing import Any

Handler = Callable[..., Coroutine[Any, Any, None]]

_handlers: dict[str, list[Handler]] = defaultdict(list)


def subscribe(event: str, handler: Handler) -> None:
    _handlers[event].append(handler)


async def publish(event: str, payload: dict[str, Any]) -> None:
    for handler in _handlers.get(event, []):
        await handler(payload)
