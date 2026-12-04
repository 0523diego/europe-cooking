"""Store adapters. Each module exposes ID, COUNTRY, API ('live' | 'catalog'),
get_url(term, limit) -> str (the same GET URL the mobile fallback uses) and
parse(raw) -> list of {n, b, p, sz, ref, img, url, cat, promo}.

Only chains whose registry entry is 'live' or 'catalog' get an adapter.
A 'blocked' chain must never get one (tests enforce this)."""
from . import consum, dia, mercadona, rewe

ADAPTERS = {m.ID: m for m in (mercadona, dia, consum, rewe)}
