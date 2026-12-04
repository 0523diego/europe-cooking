"""REWE (DE): public product search of the REWE online shop. Gives name, photo and aisle
(categoryPath) but NO price unless a market is chosen, so p is always None (api: catalog).
Calls the final URL directly (the shop.rewe.de host redirects; mobile fetchers may not follow)."""
from urllib.parse import quote

ID, COUNTRY, API = "rewe", "de", "catalog"

# categoryPath prefix -> section
_SEC = [("Obst & Gemüse", "produce"), ("Tiefkühl", "frozen"), ("Fleisch, Wurst & Fisch/Pflanzliche", "chilled"),
        ("Fleisch, Wurst & Fisch/Fisch", "fish"), ("Fleisch, Wurst & Fisch", "meat"),
        ("Käse, Eier & Molkerei", "chilled"), ("Brot", "bakery"), ("Öle, Soßen & Gewürze", "sauces"),
        ("Internationale Küche", "asian"), ("Nahrungsmittel", "dry"), ("Kochen & Backen", "dry")]


def get_url(term, limit=3):
    return f"https://www.rewe.de/shop/api/products?search={quote(term)}&objectsPerPage={limit}"


def parse(raw):
    out = []
    for p in (raw.get("_embedded") or {}).get("products", []):
        imgs = (p.get("media") or {}).get("images") or [{}]
        href = ((p.get("_links") or {}).get("detail") or {}).get("href")
        path = (p.get("_embedded") or {}).get("categoryPath") or ""
        out.append({
            "n": p.get("productName"),
            "b": (p.get("brand") or {}).get("name"),
            "p": None,
            "img": ((imgs[0].get("_links") or {}).get("self") or {}).get("href"),
            "url": ("https://www.rewe.de/shop" + href) if href else None,
            "cat": path,
            "sec": next((s for k, s in _SEC if path.startswith(k)), None),
        })
    return out
