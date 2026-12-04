"""Offline tests for matching, resolving and formatting (no network)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from lib import data, fmt, score  # noqa: E402


class TestScore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.es = data.load_dict("es")
        cls.resolver = data.Resolver(data.load_core())

    def names(self, cands, rid, fresh=False):
        return [c["n"] for c in score.rank([{"n": n} for n in cands], self.es[rid], fresh=fresh)]

    def test_trap_is_dropped(self):
        got = self.names(["Cebolleta en vinagre", "Cebollas tiernas manojo"], "green_onion")
        self.assertEqual(got, ["Cebollas tiernas manojo"])

    def test_fresh_beats_canned(self):
        got = self.names(["Mejillones en escabeche Hacendado", "Mejillones en salsa de vieira",
                          "Mejillón vivo"], "mussels", fresh=True)
        self.assertEqual(got[0], "Mejillón vivo")

    def test_partial_overlap_is_not_a_match(self):
        ranked = score.rank([{"n": "Salsa Thai Chili dulce J-Lek"}], self.es["thai_basil"], fresh=True)
        self.assertTrue(not ranked or ranked[0]["s"] < 3)

    def test_trap_inside_correct_name_does_not_drop_it(self):
        got = self.names(["Albahaca fresca", "Albahaca tailandesa"], "thai_basil")
        self.assertEqual(got[0], "Albahaca tailandesa")
        self.assertNotIn("Albahaca fresca", got)

    def test_neg_word_penalised(self):
        got = self.names(["Pechuga de pollo empanada", "Pechuga de pollo filetes"], "chicken_breast")
        self.assertEqual(got[0], "Pechuga de pollo filetes")

    def test_stopwords_and_plurals(self):
        self.assertGreaterEqual(score.score("Panceta de cerdo", self.es["pork_belly"]), 3)
        self.assertGreaterEqual(score.score("Patatas", self.es["potato"]), 3)

    def test_resolver(self):
        r = self.resolver.resolve
        self.assertEqual(r("青蔥"), "green_onion")
        self.assertEqual(r("葱"), "green_onion")          # Simplified input
        self.assertEqual(r("去骨雞腿"), "chicken_thigh")
        self.assertIsNone(r("=lomo de cerdo"))
        self.assertIsNone(r("刈包"))

    def test_units(self):
        self.assertEqual(fmt.unit_zh("€0.567/ud"), "€0.57/個")
        self.assertEqual(fmt.unit_zh("€23.56/KILO"), "€23.56/公斤")
        self.assertEqual(fmt.unit_zh("€8.63/1 Kg"), "€8.63/公斤")
        self.assertEqual(fmt.size_zh("0.4kg"), "400 公克")
        self.assertEqual(fmt.size_zh("1.0ud"), "1 個")

    def test_markdown_groups_in_aisle_order(self):
        res = {"items": [
            {"q": "冷凍水餃", "zh": "冷凍水餃", "shelf": "Gyozas congeladas", "sec": "frozen", "conf": "none"},
            {"q": "青蔥", "zh": "青蔥", "shelf": "Cebollas tiernas", "sec": "produce", "conf": "high",
             "pick": {"n": "Cebollas tiernas", "p": 1.7, "img": "https://x/y.jpg"},
             "trap": [["cebolleta", "醃小洋蔥"]], "sub": "cebolla"}]}
        md = fmt.list_md(res)
        self.assertLess(md.index("蔬果"), md.index("冷凍"))
        self.assertIn("別拿：cebolleta＝醃小洋蔥", md)
        self.assertIn("[看照片](https://x/y.jpg)", md)
        self.assertIn("價格：店內為準", md)


if __name__ == "__main__":
    unittest.main()
