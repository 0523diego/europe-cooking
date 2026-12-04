"""Load the dictionary and registry; resolve user input to a dictionary row."""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data")

SEC_ORDER = ["produce", "meat", "fish", "chilled", "bakery", "dry", "sauces", "asian", "frozen"]
OFF_COUNTRY = {"es": "spain", "de": "germany", "fr": "france", "nl": "netherlands",
               "it": "italy", "pt": "portugal", "at": "austria", "be": "belgium", "pl": "poland"}

# Simplified -> Traditional for matching only (users often type with voice input).
_S2T = str.maketrans("葱鸡猪虾酱鱼盐姜黄萝卜乌汤鲑鳕蚝面饺韩鸭里脊鲜蛋肠虾苏绍兴辣椒粉油",
                     "蔥雞豬蝦醬魚鹽薑黃蘿蔔烏湯鮭鱈蠔麵餃韓鴨里脊鮮蛋腸蝦蘇紹興辣椒粉油")


def _tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def split(cell):
    return [x.strip() for x in (cell or "").split("|") if x.strip()]


def load_core():
    return {r["id"]: r for r in _tsv(os.path.join(DATA, "ingredients-core.tsv"))}


def load_dict(cc):
    path = os.path.join(DATA, "dict", f"{cc}.tsv")
    if not os.path.exists(path):
        return {}
    return {r["id"]: r for r in _tsv(path)}


def load_registry():
    with open(os.path.join(DATA, "registry.json"), encoding="utf-8") as f:
        reg = json.load(f)
    reg.pop("_doc", None)
    return reg


def traps(row):
    """'local=中文|local2=中文' -> [(local, 中文), ...]"""
    out = []
    for t in split(row.get("trap")):
        local, _, zh = t.partition("=")
        out.append((local.strip(), zh.strip()))
    return out


class Resolver:
    def __init__(self, core):
        self.core = core
        self.names = {}                      # name -> id
        for i, r in core.items():
            for n in [i, r["zh"], r["en"].lower()] + split(r["alias"]):
                self.names.setdefault(n, i)
        self.by_len = sorted(self.names, key=len, reverse=True)

    def resolve(self, term):
        """Return core id or None. '=local term' bypasses the dictionary."""
        if term.startswith("="):
            return None
        t = term.strip().translate(_S2T)
        if t in self.names:
            return self.names[t]
        if t.lower() in self.names:
            return self.names[t.lower()]
        for n in self.by_len:                # longest name contained in the input
            if len(n) >= 2 and n in t:
                return self.names[n]
        return None
