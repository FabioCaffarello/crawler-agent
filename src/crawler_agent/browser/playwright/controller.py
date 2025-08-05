import time
from typing import Dict, Optional

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

from crawler_agent.browser import debug
from crawler_agent.browser.playwright.decorators import ActionTracker
from crawler_agent.browser.playwright.tracker import ConsoleTracker, NetworkTracker
from crawler_agent.browser.playwright.tracker_manager import TrackerManager
from crawler_agent.browser.proxy.core import Proxy
from crawler_agent.browser.session.blocks import InteractionBlock, PageSnapshot
from crawler_agent.browser.session.store import InteractionBlockStore
from crawler_agent.browser.session.types import ActionType
from crawler_agent.logger.log import setup_logging

logger = setup_logging(__name__)


class BrowserController:
    def __init__(
        self,
        headless: bool = True,
        proxy_provider: Optional[str] = None,
        debug_enabled: bool = False,
        debug_storage_dir: Optional[str] = None,
    ):
        self._debug = debug.new(
            debug_enabled=debug_enabled, debug_storage_dir=debug_storage_dir
        )
        self._headless = headless
        self._proxy_cfg = Proxy().get_proxy(proxy_provider) if proxy_provider else None
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._tracker_mgr: Optional[TrackerManager] = None
        self._session = InteractionBlockStore()

    @property
    def session(self) -> InteractionBlockStore:
        return self._session

    @property
    def tracker_manager(self) -> TrackerManager:
        return self._tracker_mgr

    async def start(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self._headless,
            proxy=self._proxy_cfg,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
            ],
        )
        self._context = await self._browser.new_context(proxy=self._proxy_cfg)
        self._page = await self._context.new_page()
        self._tracker_mgr = TrackerManager(
            page=self._page, trackers=[NetworkTracker(), ConsoleTracker()]
        )

    async def stop(self) -> None:
        if self._page:
            await self._page.close()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def wait(self, seconds: int) -> None:
        await self._page.wait_for_timeout(seconds * 1000)

    async def capture_snapshot(self) -> PageSnapshot:
        html = await self._page.content()
        screenshot = await self._page.screenshot(type="png")
        visible_texts = await self._page.evaluate(
            """() => Array.from(document.querySelectorAll('body *'))
                .filter(e => e.innerText.trim())
                .map(e => e.innerText.trim())
            """
        )
        cookies = await self._context.cookies()
        local = await self._page.evaluate(
            "() => { try { return Object.assign({}, window.localStorage); } catch { return {}; } }"
        )
        session = await self._page.evaluate(
            "() => { try { return Object.assign({}, window.sessionStorage); } catch { return {}; } }"
        )
        return PageSnapshot(
            html_base64=html.encode("utf-8").hex(),
            screenshot_base64=screenshot.hex(),
            visible_texts=visible_texts,
            cookies=cookies,
            local_storage=local,
            session_storage=session,
        )

    @ActionTracker(
        ActionType.GOTO, wait_seconds=15, meta_extractor=lambda url: {"url": url}
    )
    async def navigate(self, url: str):
        return await self._page.goto(url)

    @ActionTracker(
        ActionType.CLICK, wait_seconds=1, meta_extractor=lambda sel: {"selector": sel}
    )
    async def click(self, selector: str, timeout: int = 5000):
        return await self._page.click(selector, timeout=timeout)

    @ActionTracker(
        ActionType.CUSTOM,
        wait_seconds=0,
        meta_extractor=lambda html: {"inline_load": True},
    )
    async def load_content(self, html: str):
        return await self._page.set_content(html)

    async def save_screenshot(self, filename: str) -> None:
        if not self._page:
            raise RuntimeError("Page is not initialized")
        screenshot = await self._page.screenshot(type="png")
        self._debug.save_screenshot(filename=filename, screenshot=screenshot)

    async def save_trace(self, filename: str) -> None:
        if not self._page:
            raise RuntimeError("Page is not initialized")
        trace = await self.session.export_session()
        logger.info(f"Saving trace to {filename}")
        self._debug.save_response(
            filename=filename, response_body=trace.encode("utf-8")
        )
