"""Dia (ES): public search endpoint of dia.es. Has discount info (promo / was)."""
from urllib.parse import quote

ID, COUNTRY, API = "dia", "es", "live"


def get_url(term, limit=3):
    return f"https://www.dia.es/api/v1/search-back/search/reduced?q={quote(term)}&page=0"


def parse(raw):
    out = []
    for it in raw.get("search_items", []):
        pr = it.get("prices") or {}
        img = it.get("image") or ""
        disc = pr.get("discount_percentage") or 0
        out.append({
            "n": it.get("display_name"),
            "p": pr.get("price"),
            "ref": f"€{pr.get('price_per_unit')}/{pr.get('measure_unit')}" if pr.get("price_per_unit") else None,
            "img": ("https://www.dia.es" + img) if img else None,
            "url": ("https://www.dia.es" + it["url"]) if it.get("url") else None,
            "promo": f"-{disc}%（原價 €{pr.get('strikethrough_price')}）" if disc else None,
        })
    return out
