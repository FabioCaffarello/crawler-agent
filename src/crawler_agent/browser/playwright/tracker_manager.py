from typing import Any, Dict, List

from crawler_agent.browser.playwright.tracker import BaseTracker


class TrackerManager:

    def __init__(self, page, trackers: List[BaseTracker]):
        self._trackers = trackers
        self._pre: Dict[str, List[Any]] = {}
        for t in trackers:
            t.register(page)

    def collect_pre(self) -> Dict[str, List[Any]]:
        self._pre = {type(t).__name__: t.collect() for t in self._trackers}
        return self._pre

    def collect_post(self) -> Dict[str, List[Any]]:
        post = {}
        for t in self._trackers:
            name = type(t).__name__
            current = t.collect()
            pre = self._pre.get(name, [])
            post[name] = [e for e in current if e not in pre]
            t.reset()
        return post
