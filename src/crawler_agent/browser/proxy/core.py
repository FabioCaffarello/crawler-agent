from typing import Dict

from crawler_agent.browser.proxy.base import ProxySolver
from crawler_agent.browser.proxy.providers.brightdata import BrightDataProxySolver
from crawler_agent.browser.proxy.providers.tor import TorProxySolver


class Proxy:
    def __init__(self):
        self._solvers: Dict[str, ProxySolver] = self._intialize_solvers()

    def _intialize_solvers(self):
        return {
            "brightdata": BrightDataProxySolver,
            "tor": TorProxySolver,
        }

    def register_solver(self, solver_name: str, solver: ProxySolver):
        self._solvers[solver_name] = solver

    def get_proxy(self, solver_name: str) -> Dict[str, str]:
        if solver_name not in self._solvers:
            raise ValueError(f"No solver registered with name: {solver_name}")
        return self._solvers[solver_name]().get_proxy()
