import os
import unittest

from crawler_agent.proxy import settings
from crawler_agent.proxy.providers.tor import TorProxySolver
from crawler_agent.proxy.settings import TorSettings


class TestTorProxySolver(unittest.TestCase):
    def setUp(self):
        os.environ["TOR_HOST"] = "127.0.0.1"
        os.environ["TOR_PORT"] = "9050"

    def tearDown(self):
        os.environ.pop("TOR_HOST", None)
        os.environ.pop("TOR_PORT", None)

    def test_default_settings(self):
        solver = TorProxySolver()
        proxy = solver.get_proxy()

        self.assertIsInstance(proxy, dict)
        self.assertIn("server", proxy)
        self.assertEqual(proxy["server"], "socks5h://127.0.0.1:9050")

    def test_custom_settings(self):
        settings = TorSettings(HOST="localhost", PORT=9999)
        solver = TorProxySolver(settings)
        proxy = solver.get_proxy()

        self.assertEqual(proxy["server"], "socks5h://localhost:9999")

    def test_url_property(self):
        settings = TorSettings(HOST="tor.example.com", PORT=1080)
        self.assertEqual(settings.url, "socks5h://tor.example.com:1080")

    def test_environment_variables(self):
        solver = TorProxySolver()
        self.assertEqual(solver.settings.url, "socks5h://127.0.0.1:9050")


if __name__ == "__main__":
    unittest.main()
