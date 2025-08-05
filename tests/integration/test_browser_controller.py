import unittest

from crawler_agent.browser.playwright.controller import BrowserController
from crawler_agent.browser.session.store import InteractionBlockStore
from crawler_agent.browser.session.types import ActionType


class IntegrationTestBrowserController(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.controller = BrowserController(headless=True, debug_enabled=False)
        await self.controller.start()

    async def test_load_and_click(self):
        html = '<html><body><button id="btn">Click me</button><script>console.log("hello world");</script></body></html>'
        await self.controller.load_content(html)
        blocks = await self.controller.session.get_blocks()
        self.assertTrue(
            any(b.action_type == ActionType.CUSTOM for b in blocks),
            "CUSTOM load_content block not found in session",
        )
        load_block = next(b for b in blocks if b.action_type == ActionType.CUSTOM)
        messages = [evt.message for evt in load_block.console_events]
        self.assertTrue(
            any("hello world" in msg for msg in messages),
            "Expected console 'hello world' not found in CUSTOM load_content block",
        )

        await self.controller.click("#btn")
        blocks = await self.controller.session.get_blocks()
        self.assertTrue(
            any(b.action_type == ActionType.CLICK for b in blocks),
            "CLICK block not found in session",
        )

    async def asyncTearDown(self):
        await self.controller.stop()


if __name__ == "__main__":
    unittest.main()
