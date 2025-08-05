import asyncio

from crawler_agent.browser.playwright.controller import BrowserController
from crawler_agent.logger.log import setup_logging

logger = setup_logging(__name__)


async def main():
    enabled_proxy = False
    proxy_provider = "tor" if enabled_proxy else None
    enabled_debug = True
    debug_storage_dir = "debug"
    url = "https://www.restituicao.receita.fazenda.gov.br/"
    browser = BrowserController(
        headless=True,
        proxy_provider=proxy_provider,
        debug_enabled=enabled_debug,
        debug_storage_dir=debug_storage_dir,
    )
    await browser.start()

    await browser.navigate(url)
    await browser.wait(5)
    await browser.save_screenshot("screenshot.png")
    logger.info("Screenshot saved successfully.")
    await browser.save_trace("trace.json")
    logger.info("Session trace exported successfully.")


if __name__ == "__main__":
    asyncio.run(main())
