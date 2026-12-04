"""Offline integrity checks for data/ and the skill files.  python3 -m unittest discover tests"""
import csv
import glob
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from adapters import ADAPTERS  # noqa: E402

SEC = {"produce", "meat", "fish", "chilled", "bakery", "dry", "sauces", "asian", "frozen"}
SOLD = {"pack", "loose", "counter"}
AVAIL = {"common", "some", "asian_shop", "rare"}
VERIFIED = {"user", "llm", "y"}
KIND = {"fresh", "packaged", "asian"}
HEADER = ["id", "shelf", "query", "neg", "trap", "sec", "sold", "avail", "sub", "note", "verified"]
# Simplified characters that must never appear in user-facing text
SIMPLIFIED = set("换无锅鸡虾葱酱面饭这个说时发买爷书过对给还让认识请问谢们") - set("面")  # 面 is valid Traditional too
REQUIRED_TRAPS = {  # country -> (id, any of these local terms must be in its trap column)
    "es": ("green_onion", ["cebolleta"]),
    "de": ("green_onion", ["lauch", "porree"]),
    "fr": ("green_onion", ["ciboulette"]),
    "nl": ("green_onion", ["prei"]),
    "it": ("green_onion", ["erba cipollina"]),
    "pt": ("green_onion", ["cebolinho"]),
}


def tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


class TestData(unittest.TestCase):
    def setUp(self):
        rows = tsv(os.path.join(ROOT, "data", "ingredients-core.tsv"))
        self.core = {r[0]: r for r in rows[1:]}

    def test_core(self):
        rows = tsv(os.path.join(ROOT, "data", "ingredients-core.tsv"))[1:]
        self.assertEqual(len(rows), len(self.core), "duplicate ids in core")
        for r in rows:
            self.assertEqual(len(r), 6, r)
            self.assertIn(r[4], KIND, r)

    def test_country_dicts(self):
        files = glob.glob(os.path.join(ROOT, "data", "dict", "*.tsv"))
        self.assertTrue(files)
        for path in files:
            cc = os.path.basename(path)[:-4]
            with self.subTest(cc=cc):
                rows = tsv(path)
                self.assertEqual(rows[0], HEADER)
                ids = [r[0] for r in rows[1:]]
                self.assertEqual(len(ids), len(set(ids)), "duplicate ids")
                self.assertEqual(set(ids), set(self.core), "ids must match core exactly")
                for r in rows[1:]:
                    self.assertEqual(len(r), 11, r)
                    self.assertTrue(r[1] and r[2], f"{r[0]}: shelf and query required")
                    self.assertIn(r[5], SEC, r)
                    self.assertIn(r[6], SOLD, r)
                    self.assertIn(r[7], AVAIL, r)
                    self.assertIn(r[10], VERIFIED, r)
                    for t in filter(None, r[4].split("|")):
                        self.assertIn("=", t, f"{r[0]}: trap must be 'local=中文'")
                if cc in REQUIRED_TRAPS:
                    rid, terms = REQUIRED_TRAPS[cc]
                    trap = next(r[4] for r in rows[1:] if r[0] == rid).lower()
                    self.assertTrue(any(t in trap for t in terms), f"{cc}/{rid} missing trap {terms}")

    def test_country_notes_exist_for_each_dict(self):
        for path in glob.glob(os.path.join(ROOT, "data", "dict", "*.tsv")):
            cc = os.path.basename(path)[:-4]
            note = os.path.join(ROOT, "references", "countries", f"{cc}.md")
            self.assertTrue(os.path.exists(note), f"missing {note}")
            self.assertLessEqual(os.path.getsize(note), 3500, f"{note} over ~3 KB")

    def test_registry(self):
        with open(os.path.join(ROOT, "data", "registry.json"), encoding="utf-8") as f:
            reg = json.load(f)
        reg.pop("_doc")
        for cc, c in reg.items():
            for cid, ch in c["chains"].items():
                with self.subTest(chain=f"{cc}/{cid}"):
                    self.assertIn(ch["api"], {"live", "catalog", "planned_html", "blocked", "none"})
                    if ch["api"] in ("live", "catalog"):
                        self.assertIn(ch.get("adapter"), ADAPTERS)
                    else:
                        self.assertNotIn("adapter", ch, "only live/catalog chains may have an adapter")
                    if ch["api"] == "blocked":
                        self.assertNotIn(cid, ADAPTERS, "blocked chains must never get an adapter")

    def test_no_simplified_chinese(self):
        paths = glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True) + \
            glob.glob(os.path.join(ROOT, "data", "**", "*.tsv"), recursive=True)
        for p in paths:
            with open(p, encoding="utf-8") as f:
                bad = SIMPLIFIED & set(f.read())
            self.assertFalse(bad, f"{os.path.relpath(p, ROOT)} has Simplified characters: {bad}")

    def test_skill_md_size(self):
        size = os.path.getsize(os.path.join(ROOT, "SKILL.md"))
        self.assertLessEqual(size, 12 * 1024, f"SKILL.md is {size} bytes; keep it ≤12 KB")


if __name__ == "__main__":
    unittest.main()
