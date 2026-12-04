"""Live canary tests (network). Run with:  LIVE=1 python3 -m unittest tests.test_live"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import shop  # noqa: E402
from lib import cache, http  # noqa: E402


@unittest.skipUnless(os.environ.get("LIVE"), "set LIVE=1 to run network tests")
class TestLive(unittest.TestCase):
    def setUp(self):
        cache.ENABLED = False
        http.TRACE.clear()

    def test_doctor(self):
        out = shop.cmd_doctor()
        for k, v in out.items():
            self.assertIn(v, (True, "ok"), f"{k}: {v}")

    def test_live_item_shape_and_size(self):
        res = shop.Shop("es", "mercadona").list(["青蔥"])
        it = res["items"][0]
        self.assertEqual(it["conf"], "high")
        self.assertTrue(it["pick"].get("img") and it["pick"].get("p"))
        import json
        self.assertLess(len(json.dumps(it, ensure_ascii=False, separators=(",", ":")).encode()), 1000)

    def test_blocked_chain_is_never_requested(self):
        shop.Shop("de", "lidl").list(["豆腐"])
        self.assertFalse([h for h in http.TRACE if "lidl" in h], http.TRACE)


if __name__ == "__main__":
    unittest.main()
