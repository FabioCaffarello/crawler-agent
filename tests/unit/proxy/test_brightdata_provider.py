import os
import unittest

from crawler_agent.proxy.providers.brightdata import BrightDataProxySolver
from crawler_agent.proxy.settings import BrightDataSettings


class TestBrightDataProxySolver(unittest.TestCase):
    def setUp(self):
        os.environ["BRIGHTDATA_USER"] = "myuser"
        os.environ["BRIGHTDATA_PASSWORD"] = "mypassword"
        os.environ["BRIGHTDATA_HOST"] = "proxy.example.com"
        os.environ["BRIGHTDATA_PORT"] = "22225"

    def tearDown(self):
        os.environ.pop("BRIGHTDATA_USER", None)
        os.environ.pop("BRIGHTDATA_PASSWORD", None)
        os.environ.pop("BRIGHTDATA_HOST", None)
        os.environ.pop("BRIGHTDATA_PORT", None)

    def test_default_settings(self):
        solver = BrightDataProxySolver()
        proxy = solver.get_proxy()

        self.assertIsInstance(proxy, dict)
        self.assertIn("server", proxy)
        self.assertEqual(
            proxy["server"], "http://myuser:mypassword@proxy.example.com:22225/"
        )
        self.assertEqual(proxy["username"], "myuser")
        self.assertEqual(proxy["password"], "mypassword")

    def test_custom_settings(self):
        settings = BrightDataSettings(
            USER="customuser", PASSWORD="custompass", HOST="custom.proxy.io", PORT=1234
        )
        solver = BrightDataProxySolver(settings)
        proxy = solver.get_proxy()

        self.assertEqual(
            proxy["server"], "http://customuser:custompass@custom.proxy.io:1234/"
        )
        self.assertEqual(proxy["username"], "customuser")
        self.assertEqual(proxy["password"], "custompass")

    def test_url_property(self):
        settings = BrightDataSettings(
            USER="user123", PASSWORD="pass123", HOST="url.proxy.net", PORT=8080
        )
        self.assertEqual(settings.url, "http://user123:pass123@url.proxy.net:8080/")


if __name__ == "__main__":
    unittest.main()
