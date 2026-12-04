"""Reference photo for an ingredient: lead image of its English Wikipedia article.
Shown as '參考照，非該店商品' — never presented as the store's product."""
from urllib.parse import quote

from . import cache, http

TTL = 90 * cache.DAY


def get_url(title):
    return f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title)}"


def ref_image(title):
    if not title:
        return None
    url = get_url(title)
    hit = cache.get(url, TTL)
    if hit is not None:
        return hit or None
    try:
        raw = http.get_json(url, timeout=10, ua=http.UA)
        img = (raw.get("thumbnail") or {}).get("source", "")
    except http.FetchError:
        return None
    cache.put(url, img)
    return img or None
