"""Mercadona (ES): public Algolia search used by tienda.mercadona.es (unofficial; key is the
site's public search-only key and may change). Warehouse 4315 is a reference price; most
products have one national price."""
from urllib.parse import quote

ID, COUNTRY, API = "mercadona", "es", "live"
_APP, _KEY, _WH = "7UZJKL1DJ0", "9d8f2e39e90df472b4f2e559a116fe17", "4315"


def get_url(term, limit=3):
    return (f"https://7uzjkl1dj0-dsn.algolia.net/1/indexes/products_prod_{_WH}_es"
            f"?query={quote(term)}&hitsPerPage={limit}"
            f"&x-algolia-application-id={_APP}&x-algolia-api-key={_KEY}")


def parse(raw):
    out = []
    for h in raw.get("hits", []):
        p = h.get("price_instructions") or {}
        cats = h.get("categories") or [{}]
        out.append({
            "n": h.get("display_name"),
            "b": "Hacendado" if "hacendado" in (h.get("display_name") or "").lower() else None,
            "p": _f(p.get("unit_price")),
            "sz": f"{p.get('unit_size')}{p.get('size_format') or ''}" if p.get("unit_size") else None,
            "ref": f"€{p.get('reference_price')}/{p.get('reference_format')}" if p.get("reference_price") else None,
            "img": h.get("thumbnail"),
            "url": h.get("share_url"),
            "cat": cats[0].get("name"),
        })
    return out


def _f(x):
    try:
        return round(float(x), 2)
    except (TypeError, ValueError):
        return None
