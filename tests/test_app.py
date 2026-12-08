import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

os.environ["TEMPCONV_QUIET"] = "1"
from backend.converter import convert, convert_to_others, normalize_unit  # noqa: E402
from backend.server import Handler  # noqa: E402


class ConverterTests(unittest.TestCase):
    def test_task_example(self):
        r = convert_to_others(25, "C")
        self.assertAlmostEqual(r["F"], 77.0)
        self.assertAlmostEqual(r["K"], 298.15)

    def test_known_values(self):
        for v, s, d, exp in [(0, "C", "F", 32), (212, "F", "C", 100), (-40, "C", "F", -40),
                             (0, "K", "C", -273.15), (32, "F", "K", 273.15)]:
            self.assertAlmostEqual(convert(v, s, d), exp, places=6)

    def test_units_and_limits(self):
        self.assertEqual(normalize_unit(" Kelvin "), "K")
        with self.assertRaises(ValueError):
            normalize_unit("X")
        with self.assertRaises(ValueError):
            convert(-1, "K", "C")


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def post(self, body):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        req = urllib.request.Request(self.base + "/api/convert", data=data,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_convert_ok(self):
        status, body = self.post({"value": 25, "unit": "C"})
        self.assertEqual(status, 200)
        self.assertEqual(body["results"], {"F": 77.0, "K": 298.15})

    def test_validation(self):
        self.assertEqual(self.post({"value": "abc", "unit": "C"})[0], 400)
        self.assertEqual(self.post({"value": 1, "unit": "Z"})[0], 400)
        self.assertEqual(self.post({"value": -5, "unit": "K"})[0], 400)
        self.assertEqual(self.post({"value": 1})[0], 400)
        self.assertEqual(self.post(b"not json")[0], 400)
        self.assertEqual(self.post({"value": True, "unit": "C"})[0], 400)
        self.assertEqual(self.post({"value": 1e999, "unit": "C"})[0], 400)

    def test_health_and_static(self):
        with urllib.request.urlopen(self.base + "/api/health") as r:
            self.assertEqual(json.loads(r.read()), {"status": "ok"})
        with urllib.request.urlopen(self.base + "/") as r:
            self.assertIn(b"Temperature Converter", r.read())
        with urllib.request.urlopen(self.base + "/app.js") as r:
            self.assertEqual(r.status, 200)

    def test_path_traversal_blocked(self):
        req = urllib.request.Request(self.base + "/..%2Fbackend%2Fserver.py")
        try:
            urllib.request.urlopen(req)
            self.fail("should not serve files outside frontend/")
        except urllib.error.HTTPError as e:
            self.assertIn(e.code, (403, 404))


if __name__ == "__main__":
    unittest.main()
