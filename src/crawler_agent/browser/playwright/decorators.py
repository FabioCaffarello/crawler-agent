import time
from functools import wraps
from typing import Any, Callable, Dict

from crawler_agent.browser.session.blocks import InteractionBlock, PageSnapshot
from crawler_agent.browser.session.types import ActionType


class ActionTracker:

    def __init__(
        self,
        action_type: ActionType,
        wait_seconds: int = 0,
        meta_extractor: Callable[..., Dict[str, Any]] = None,
    ):
        self.action_type = action_type
        self.wait_seconds = wait_seconds
        self.meta_extractor = meta_extractor or (lambda *args, **kwargs: {})

    def __call__(self, fn: Callable) -> Callable:
        @wraps(fn)
        async def wrapper(controller, *args, **kwargs):
            ts = time.time()
            # pre-capture
            pre_snap: PageSnapshot = await controller.capture_snapshot()
            pre_events = controller.tracker_manager.collect_pre()

            error = None
            result = None
            try:
                result = await fn(controller, *args, **kwargs)
                if self.wait_seconds:
                    await controller.wait(self.wait_seconds)
            except Exception as exc:
                error = exc

            # post-capture
            post_snap: PageSnapshot = await controller.capture_snapshot()
            post_events = controller.tracker_manager.collect_post()

            # metadata
            metadata = self.meta_extractor(*args, **kwargs)

            # build block
            block = InteractionBlock(
                action_type=self.action_type,
                action_metadata=metadata,
                timestamp=ts,
                pre_context=pre_snap,
                post_context=post_snap,
                success=(error is None),
                network_events=post_events.get("NetworkTracker", []),
                console_events=post_events.get("ConsoleTracker", []),
                notes=[str(error)] if error else [],
            )
            await controller.session.add_block(block)
            if error:
                raise error
            return result

        return wrapper
