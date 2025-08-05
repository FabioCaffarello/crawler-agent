from typing import Dict, Optional

from crawler_agent.browser.proxy.base import ProxySolver
from crawler_agent.browser.proxy.settings import TorSettings


class TorProxySolver(ProxySolver):
    def __init__(self, settings: Optional[TorSettings] = None):
        self.settings: TorSettings = settings or TorSettings()

    def get_proxy(self) -> Dict[str, str]:
        return {
            "server": self.settings.url,
        }
