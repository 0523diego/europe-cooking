"""Open Food Facts (open data, ODbL): Europe-wide packaged products with local names and photos.
Search is rate-limited by OFF (10 req/min), so requests to it are spaced 6 s apart and cached 30 days.
No prices; community store tags may be stale, so OFF results are never 'high' confidence."""
from urllib.parse import quote

from . import cache, data, http

TTL = 30 * cache.DAY
FIELDS = "product_name,brands,image_front_small_url,code"


def get_url(term, cc, store_tag=None, limit=3):
    u = (f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={quote(term)}"
         f"&tagtype_0=countries&tag_contains_0=contains&tag_0={data.OFF_COUNTRY.get(cc, cc)}")
    if store_tag:
        u += f"&tagtype_1=stores&tag_contains_1=contains&tag_1={quote(store_tag)}"
    return u + f"&json=1&page_size={limit}&fields={FIELDS}"


def search(term, cc, store_tag=None, limit=8):
    url = get_url(term, cc, store_tag, limit)
    raw = cache.get(url, TTL)
    if raw is None:
        raw = http.get_json(url, min_interval=6.0, timeout=25, ua=http.UA)
        cache.put(url, raw)
    out = []
    for p in raw.get("products", []):
        if not p.get("product_name"):
            continue
        out.append({"n": p["product_name"], "b": (p.get("brands") or "").split(",")[0].strip() or None,
                    "img": p.get("image_front_small_url"),
                    "url": f"https://world.openfoodfacts.org/product/{p['code']}" if p.get("code") else None})
    return out


def store_count(cc, store_tag):
    """Number of OFF products tagged with this country + store (for registry off_count)."""
    url = get_url("", cc, store_tag, 1)
    raw = http.get_json(url, min_interval=6.0, timeout=25, ua=http.UA)
    return raw.get("count", 0)
