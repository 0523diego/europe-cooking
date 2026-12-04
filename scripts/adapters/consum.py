"""Consum (ES, mainly Valencia/Catalonia): public catalog search of tienda.consum.es."""
from urllib.parse import quote

ID, COUNTRY, API = "consum", "es", "live"


def get_url(term, limit=3):
    return f"https://tienda.consum.es/api/rest/V1.0/catalog/product?q={quote(term)}&limit={limit}"


def parse(raw):
    out = []
    for p in raw.get("products", []):
        pd = p.get("productData") or {}
        prices = (p.get("priceData") or {}).get("prices") or [{}]
        val = prices[0].get("value") or {}
        unit = (p.get("priceData") or {}).get("unitPriceUnitType")
        out.append({
            "n": pd.get("name"),
            "b": (pd.get("brand") or {}).get("name"),
            "p": val.get("centAmount"),
            "sz": _size(pd.get("description"), pd.get("name")),
            "ref": f"€{val.get('centUnitAmount')}/{unit}" if val.get("centUnitAmount") and unit else None,
            "img": pd.get("imageURL") or ((p.get("media") or [{}])[0].get("url")),
            "url": pd.get("url"),
        })
    return out


def _size(desc, name):
    """'Leche Semidesnatada Brik 1 L' -> '1 L' (the part after the name)."""
    if desc and name and desc.startswith(name):
        return desc[len(name):].strip() or None
    return None
