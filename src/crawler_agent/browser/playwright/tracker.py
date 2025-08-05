import time
from abc import ABC, abstractmethod
from typing import Any, List

from playwright.async_api import Page, Request, Response

from crawler_agent.browser.session.blocks import ConsoleEvent, NetworkEvent


class BaseTracker(ABC):
    @abstractmethod
    def register(self, page: Page) -> None: ...
    @abstractmethod
    def collect(self) -> List[Any]: ...
    @abstractmethod
    def reset(self) -> None: ...


class NetworkTracker(BaseTracker):
    def __init__(self):
        self._events: List[NetworkEvent] = []

    def register(self, page: Page) -> None:
        page.on("request", self._on_request)
        page.on("response", self._on_response)

    def _on_request(self, request: Request) -> None:
        self._events.append(
            NetworkEvent(
                request_url=request.url,
                method=request.method,
                status_code=0,
                response_time_ms=0,
                headers=dict(request.headers),
                response_snippet=None,
                type=request.resource_type,
            )
        )

    def _on_response(self, response: Response) -> None:

        try:
            timing = response.timing
            duration = (timing.response_end or 0) - (timing.request_start or 0)
        except Exception:
            duration = 0

        self._events.append(
            NetworkEvent(
                request_url=response.url,
                method=response.request.method,
                status_code=response.status,
                response_time_ms=duration,
                headers=dict(response.headers),
                response_snippet=None,
                type=response.request.resource_type,
            )
        )

    def collect(self) -> List[NetworkEvent]:
        return list(self._events)

    def reset(self) -> None:
        self._events.clear()


class ConsoleTracker(BaseTracker):
    def __init__(self):
        self._events: List[ConsoleEvent] = []

    def register(self, page: Page) -> None:
        page.on("console", self._on_console)

    def _on_console(self, message) -> None:
        self._events.append(
            ConsoleEvent(
                level=message.type,
                message=message.text,
                timestamp=time.time(),
            )
        )

    def collect(self) -> List[ConsoleEvent]:
        return list(self._events)

    def reset(self) -> None:
        self._events.clear()
