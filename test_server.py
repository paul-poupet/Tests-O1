import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from server import make_server


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(host="127.0.0.1", port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.client = build_opener(ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def get(self, path):
        return self.client.open(self.base + path, timeout=3)

    def test_health_is_json_over_http(self):
        with self.get("/api/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers.get_content_type(), "application/json")
            self.assertEqual(json.load(response)["status"], "ok")

    def test_home_serves_the_button_as_html(self):
        with self.get("/") as response:
            self.assertEqual(response.headers.get_content_type(), "text/html")
            self.assertIn("<button", response.read().decode("utf-8"))

    def test_head_health_has_no_body(self):
        request = Request(self.base + "/api/health", method="HEAD")
        with self.client.open(request, timeout=3) as response:
            self.assertEqual(response.status, 200)
            self.assertGreater(int(response.headers["Content-Length"]), 0)
            self.assertEqual(response.read(), b"")

    def test_addition_accepts_decimals_and_negative_numbers(self):
        with self.get("/api/add?a=2.5&b=-1") as response:
            self.assertEqual(json.load(response)["sum"], 1.5)

    def test_invalid_additions_return_json_errors(self):
        queries = ("a=1", "a=&b=2", "a=text&b=2", "a=NaN&b=2",
                   "a=inf&b=2", "a=1e308&b=1e308", "a=1&a=2&b=3",
                   "a=1&b=2&extra=3")
        for query in queries:
            with self.subTest(query=query):
                with self.assertRaises(HTTPError) as caught:
                    self.get("/api/add?" + query)
                with caught.exception as response:
                    self.assertEqual(response.code, 400)
                    self.assertTrue(json.load(response)["error"])

    def test_application_files_are_not_served(self):
        with self.assertRaises(HTTPError) as caught:
            self.get("/server.py")
        with caught.exception as response:
            self.assertEqual(response.code, 404)


if __name__ == "__main__":
    unittest.main()
