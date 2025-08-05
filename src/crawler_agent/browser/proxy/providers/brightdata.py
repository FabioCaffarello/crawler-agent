from typing import Dict, Optional

from crawler_agent.browser.proxy.base import ProxySolver
from crawler_agent.browser.proxy.settings import BrightDataSettings


class BrightDataProxySolver(ProxySolver):
    def __init__(self, settings: Optional[BrightDataSettings] = None):
        self.settings: BrightDataSettings = settings or BrightDataSettings()

    def get_proxy(self) -> Dict[str, str]:
        return {
            "server": self.settings.url,
            "username": self.settings.USER,
            "password": self.settings.PASSWORD,
        }
