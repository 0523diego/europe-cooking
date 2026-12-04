#!/usr/bin/env python3
"""europe-cooking shopping lookup. Python stdlib + curl only.

  shop.py --country es --chain mercadona list 青蔥 豆腐 雞腿 [--format md]
  shop.py --country de --chain lidl list 青蔥 "=Frühlingszwiebeln"     # '=' = raw local term
  shop.py --country de resolve 青蔥 葱          # offline: dictionary row only
  shop.py --country es --chain dia urls 豆腐    # GET URLs for environments without Bash
  shop.py --country de chains                   # chains and what data each gives
  shop.py doctor                                # canary query per adapter
  shop.py --country de verify [--off-coverage]  # dictionary hit rate / OFF store coverage

Output: one-line JSON (default) or ready-to-paste Markdown (--format md).
Fallback per item: user's chain adapter -> OFF country+store -> other adapter in the same
country (as a look-alike reference) -> OFF country only -> dictionary + reference photo.
Chains marked 'blocked' in data/registry.json are never requested.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from adapters import ADAPTERS  # noqa: E402
from lib import cache, data, fmt, http, off, refimg, score  # noqa: E402

STORE_TTL = cache.DAY
OFF_MIN_COUNT = 200          # below this, OFF store filtering is too sparse to help
MAX_OFF_ITEMS = 8            # OFF lookups per list (rate limit 10/min)


def store_search(adapter, term, limit):
    url = adapter.get_url(term, limit)
    raw = cache.get(url, STORE_TTL)
    if raw is None:
        raw = http.get_json(url)
        cache.put(url, raw)
    return adapter.parse(raw)[:limit]


def compact(d):
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


class Shop:
    def __init__(self, cc, chain, alts=2, small_pack=False):
        self.cc, self.chain, self.alts, self.small_pack = cc, chain, alts, small_pack
        self.reg = data.load_registry()
        if cc not in self.reg:
            raise SystemExit(json.dumps({"e": "unknown_country", "known": sorted(self.reg)}))
        self.country = self.reg[cc]
        self.core, self.dict = data.load_core(), data.load_dict(cc)
        self.resolver = data.Resolver(self.core)
        self.off_budget = MAX_OFF_ITEMS
        ch = self.country["chains"].get(chain or "", {})
        self.chain_info = ch
        self.own = ADAPTERS.get(ch.get("adapter")) if ch.get("api") in ("live", "catalog") else None
        self.others = [ADAPTERS[c["adapter"]] for k, c in self.country["chains"].items()
                       if k != chain and c.get("api") in ("live", "catalog") and c.get("adapter") in ADAPTERS]

    # ---- one item -------------------------------------------------------
    def lookup(self, q):
        cid = self.resolver.resolve(q)
        row = self.dict.get(cid) if cid else None
        raw = q[1:] if q.startswith("=") else None
        terms = data.split(row["query"])[:2] if row else [raw or q]
        it = {"q": q, "id": cid, "zh": self.core[cid]["zh"] if cid else q.lstrip("=")}
        if row:
            it.update(shelf=row["shelf"], sec=row["sec"], sold=row["sold"], avail=row["avail"],
                      sub=row["sub"], trap=data.traps(row) or None)
        errs = []
        loose = row and row["sold"] in ("loose", "counter")
        stages = []
        if self.own:
            stages.append(("own", self.own))
        off_ok = self.chain_info.get("off_count", OFF_MIN_COUNT) >= OFF_MIN_COUNT
        if not loose and self.chain_info.get("off_tag") and off_ok:
            stages.append(("off_store", self.chain_info["off_tag"]))
        stages += [("other", a) for a in self.others]
        if not loose:
            stages.append(("off_country", None))

        for kind, src in stages:
            for term in (terms if kind in ("own", "other") else terms[:1]):
                try:
                    if kind in ("own", "other"):
                        cands = store_search(src, term, 10)
                        name = src.ID
                    else:
                        if self.off_budget <= 0:
                            break
                        self.off_budget -= 1
                        cands = off.search(term, self.cc, src)
                        name = "Open Food Facts"
                except http.FetchError as e:
                    errs.append(e.code)
                    break
                fresh = bool(cid) and self.core[cid]["kind"] == "fresh"
                ranked = score.rank(cands, row, raw or q, self.small_pack, fresh)
                if ranked and ranked[0]["s"] >= (3 if row else 1):
                    top = ranked[0]
                    conf = {"own": "high" if top["s"] >= 3 else "low", "off_store": "med",
                            "other": "med", "off_country": "low"}[kind]
                    if not row:
                        conf = "low"
                    pick = {k: top.get(k) for k in ("n", "b", "p", "sz", "ref", "img", "url", "promo")}
                    pick["sz"] = fmt.size_zh(pick["sz"]) if pick["sz"] else None
                    pick["ref"] = fmt.unit_zh(pick["ref"]) if pick["ref"] else None
                    it.update(conf=conf, src=name, pick=compact(pick))
                    if kind == "other":
                        it["via"] = src.ID
                    if not it.get("sec") and top.get("sec"):
                        it["sec"] = top["sec"]
                    if self.alts:
                        it["alts"] = [compact({k: c.get(k) for k in ("n", "p", "img")})
                                      for c in ranked[1:1 + self.alts]]
                    return compact(it), errs
        it["conf"] = "none"
        if cid:
            it["ref_img"] = refimg.ref_image(self.core[cid].get("wiki"))
        return compact(it), errs

    def list(self, qs):
        res = {"cc": self.cc, "chain": self.chain, "items": [], "errs": []}
        with ThreadPoolExecutor(max_workers=4) as ex:
            for it, errs in ex.map(self.lookup, qs):
                res["items"].append(it)
                res["errs"] += [{"q": it["q"], "e": e} for e in sorted(set(errs))]
        return compact(res)

    def urls(self, qs):
        out = []
        for q in qs:
            cid = self.resolver.resolve(q)
            row = self.dict.get(cid) if cid else None
            term = data.split(row["query"])[0] if row else q.lstrip("=")
            u = {"q": q, "term": term}
            if self.own:
                u["store"] = self.own.get_url(term, 3)
            u["off"] = off.get_url(term, self.cc, self.chain_info.get("off_tag"))
            out.append(u)
        return out


def to_html(res, shop):
    """Fill assets/shopping-list.html with the result (checkboxes, photos, ask-staff card)."""
    path = os.path.join(data.ROOT, "assets", "shopping-list.html")
    with open(path, encoding="utf-8") as f:
        page = f.read()
    payload = dict(res, ask=shop.country.get("ask"),
                   chain_name=shop.chain_info.get("name") or shop.chain)
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    return page.replace("/*DATA*/null", blob)


def cmd_chains(reg, cc):
    label = {"live": "即時價格＋實品照", "catalog": "實品照＋走道分類（無價格）",
             "blocked": "社群商品照＋貨架名字典（店家擋查詢）"}
    return [{"id": k, "name": c["name"], "data": label.get(c["api"], "社群商品照＋貨架名字典")}
            for k, c in reg[cc]["chains"].items()]


def cmd_doctor():
    canary = {"mercadona": "leche", "dia": "leche", "consum": "leche", "rewe": "Milch"}
    out = {"curl": http.have_curl()}
    for aid, mod in ADAPTERS.items():
        try:
            r = store_search(mod, canary[aid], 3)
            ok = bool(r) and bool(r[0].get("n")) and bool(r[0].get("img")) and \
                (mod.API == "catalog" or r[0].get("p") is not None)
            out[aid] = "ok" if ok else "bad_shape"
        except http.FetchError as e:
            out[aid] = e.code
    try:
        out["off"] = "ok" if off.search("tofu", "de", "lidl") else "empty"
    except http.FetchError as e:
        out["off"] = e.code
    return out


def cmd_verify(shop, coverage):
    if coverage:
        res = {}
        for k, c in shop.country["chains"].items():
            if c.get("off_tag"):
                try:
                    res[k] = off.store_count(shop.cc, c["off_tag"])
                except http.FetchError as e:
                    res[k] = e.code
        return res
    rows = [r for r in shop.dict.values() if shop.core[r["id"]]["kind"] != "fresh" and r["sold"] == "pack"]
    misses, errors = [], []
    for r in rows:
        try:
            hit = score.rank(off.search(data.split(r["query"])[0], shop.cc), r)
        except http.FetchError as e:
            errors.append({"id": r["id"], "e": e.code})    # source failed: not evidence either way
            continue
        if not hit or hit[0]["s"] < 1:
            misses.append({"id": r["id"], "query": data.split(r["query"])[0]})
    answered = len(rows) - len(errors)
    return {"checked": len(rows), "answered": answered,
            "hit_rate": round(1 - len(misses) / answered, 2) if answered else None,
            "misses": misses, "errors": errors}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--country", default="es")
    ap.add_argument("--chain")
    ap.add_argument("--format", choices=["json", "md", "html"], default="json")
    ap.add_argument("--alts", type=int, default=2)
    ap.add_argument("--small-pack", action="store_true")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--trace", action="store_true", help="print requested hosts to stderr")
    ap.add_argument("--off-coverage", action="store_true")
    ap.add_argument("cmd", choices=["list", "resolve", "urls", "chains", "doctor", "verify"])
    ap.add_argument("terms", nargs="*")
    a = ap.parse_args()
    exit_code = 0
    cache.ENABLED = not a.no_cache
    if a.cmd in ("list", "verify", "doctor") and not http.have_curl():
        print(json.dumps({"e": "no_curl"}))
        sys.exit(2)

    if a.cmd == "doctor":
        out = cmd_doctor()
    elif a.cmd == "chains":
        out = cmd_chains(data.load_registry(), a.country)
    else:
        shop = Shop(a.country.lower(), (a.chain or "").lower() or None, a.alts, a.small_pack)
        if a.cmd == "resolve":
            out = [compact({"q": q, "id": (cid := shop.resolver.resolve(q)), **(shop.dict.get(cid) or {})})
                   for q in a.terms]
        elif a.cmd == "urls":
            out = shop.urls(a.terms)
        elif a.cmd == "verify":
            out = cmd_verify(shop, a.off_coverage)
        else:
            out = shop.list(a.terms)
            all_failed = bool(out.get("errs")) and all(it.get("conf") == "none" for it in out["items"])
            if a.format == "md":
                print(fmt.list_md(out))
                out = None
            elif a.format == "html":
                print(to_html(out, shop))
                out = None
            if all_failed:
                exit_code = 2
    if out is not None:
        print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    if a.trace:
        print("hosts: " + ",".join(sorted(set(http.TRACE))), file=sys.stderr)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
