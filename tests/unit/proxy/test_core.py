import os
import unittest
from typing import Dict

from crawler_agent.proxy.base import ProxySolver
from crawler_agent.proxy.core import Proxy


class DummyProxySolver(ProxySolver):
    def get_proxy(self) -> Dict[str, str]:
        return {"server": "http://dummy.proxy:8080"}


class TestProxyManager(unittest.TestCase):
    def setUp(self):
        # Define env vars para o BrightData
        os.environ["BRIGHTDATA_USER"] = "testuser"
        os.environ["BRIGHTDATA_PASSWORD"] = "testpass"
        os.environ["BRIGHTDATA_HOST"] = "proxy.test.com"
        os.environ["BRIGHTDATA_PORT"] = "1234"
        # Define env vars para o Tor
        os.environ["TOR_HOST"] = "127.0.0.1"
        os.environ["TOR_PORT"] = "9050"
        self.manager = Proxy()

    def tearDown(self):
        os.environ.pop("BRIGHTDATA_USER", None)
        os.environ.pop("BRIGHTDATA_PASSWORD", None)
        os.environ.pop("BRIGHTDATA_HOST", None)
        os.environ.pop("BRIGHTDATA_PORT", None)
        os.environ.pop("TOR_HOST", None)
        os.environ.pop("TOR_PORT", None)

    def test_initial_solvers(self):
        self.assertIn("brightdata", self.manager._solvers)
        self.assertIn("tor", self.manager._solvers)
        proxy = self.manager.get_proxy("tor")
        self.assertEqual(proxy["server"], "socks5h://127.0.0.1:9050")

    def test_get_proxy_brightdata(self):
        proxy = self.manager.get_proxy("brightdata")
        expected = "http://testuser:testpass@proxy.test.com:1234/"
        self.assertEqual(proxy["server"], expected)
        self.assertEqual(proxy["username"], "testuser")
        self.assertEqual(proxy["password"], "testpass")

    def test_get_proxy_tor(self):
        proxy = self.manager.get_proxy("tor")
        expected = "socks5h://127.0.0.1:9050"
        self.assertEqual(proxy["server"], expected)

    def test_register_custom_solver(self):
        self.manager.register_solver("dummy", DummyProxySolver)
        proxy = self.manager.get_proxy("dummy")
        self.assertEqual(proxy["server"], "http://dummy.proxy:8080")

    def test_get_proxy_nonexistent_solver_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.manager.get_proxy("not-exist")


if __name__ == "__main__":
    unittest.main()
