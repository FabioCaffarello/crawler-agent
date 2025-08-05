import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from crawler_agent.browser.playwright.controller import BrowserController
from crawler_agent.browser.session.blocks import PageSnapshot
from crawler_agent.browser.session.types import ActionType


class TestBrowserController(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.controller = BrowserController(headless=True)

    @patch("crawler_agent.browser.playwright.controller.async_playwright")
    async def test_start_initializes_browser(self, mock_async_playwright):
        # mock async_playwright() (o callable)
        mock_instance = AsyncMock()
        mock_instance.start = AsyncMock()

        mock_playwright = AsyncMock()
        mock_browser = AsyncMock()
        mock_context = AsyncMock()
        mock_page = AsyncMock()

        mock_playwright.chromium.launch.return_value = mock_browser
        mock_browser.new_context.return_value = mock_context
        mock_context.new_page.return_value = mock_page

        mock_instance.start.return_value = mock_playwright
        mock_async_playwright.return_value = mock_instance

        await self.controller.start()

        self.assertEqual(self.controller._page, mock_page)

    @patch.object(BrowserController, "_capture_snapshot")
    @patch("crawler_agent.browser.playwright.controller.time")
    async def test_navigate_creates_block(self, mock_time, mock_capture):
        mock_time.time.return_value = 123.456

        snapshot = PageSnapshot(
            html_base64="dGVzdA==",
            screenshot_base64="dGVzdA==",
            visible_texts=["example"],
            cookies=[],
            local_storage={},
            session_storage={},
        )
        mock_capture.return_value = snapshot

        self.controller._page = AsyncMock()
        self.controller._page.goto.return_value = MagicMock(status=200)

        block = await self.controller.navigate("https://example.com")
        blocks = await self.controller.session.get_blocks()

        assert block.success is True
        assert block.action_type == ActionType.GOTO
        assert len(blocks) == 1

    @patch.object(BrowserController, "_capture_snapshot")
    @patch("crawler_agent.browser.playwright.controller.time")
    async def test_click_creates_block_success(self, mock_time, mock_capture):
        mock_time.time.return_value = 789.012
        snapshot = PageSnapshot(
            html_base64="dGVzdA==",
            screenshot_base64="dGVzdA==",
            visible_texts=["test"],
            cookies=[],
            local_storage={},
            session_storage={},
        )
        mock_capture.return_value = snapshot

        self.controller._page = AsyncMock()
        self.controller._page.click = AsyncMock(return_value=None)

        await self.controller.click("#submit")

        blocks = await self.controller.session.find_blocks_by_action(ActionType.CLICK)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0].action_metadata["selector"], "#submit")
        self.assertTrue(blocks[0].success)

    @patch("crawler_agent.browser.playwright.controller.debug")
    async def test_save_response_raises_without_page(self, mock_debug):
        with self.assertRaises(RuntimeError):
            self.controller.save_response("file.txt", b"data")

    @patch("crawler_agent.browser.playwright.controller.debug")
    async def test_save_screenshot_raises_without_page(self, mock_debug):
        with self.assertRaises(RuntimeError):
            await self.controller.save_screenshot("screen.png")

    @patch("crawler_agent.browser.playwright.controller.debug")
    async def test_save_response_calls_debug(self, mock_debug):
        mock_debug_instance = MagicMock()
        mock_debug.new.return_value = mock_debug_instance

        controller = BrowserController()
        controller._page = MagicMock()
        controller.save_response("file.txt", b"abc123")

        mock_debug_instance.save_response.assert_called_once()

    @patch("crawler_agent.browser.playwright.controller.debug")
    async def test_save_screenshot_calls_debug(self, mock_debug):
        mock_debug_instance = MagicMock()
        mock_debug.new.return_value = mock_debug_instance

        controller = BrowserController()
        mock_page = AsyncMock()
        mock_page.screenshot = AsyncMock(return_value=b"imagebytes")
        controller._page = mock_page

        await controller.save_screenshot("shot.png")

        mock_debug_instance.save_screenshot.assert_called_once()
