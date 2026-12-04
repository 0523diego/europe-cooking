# Supermarket endpoint probe (2026-12-04)

Method: one plain request per endpoint with an honest User-Agent
(`europe-cooking-skill/0.1 (...)`), no login, no cookies, no bot-protection bypass.
Run with `curl` (Python `urllib` fails certificate checks behind some proxies; the
original scripts use curl for the same reason).

| Chain | Country | Endpoint tried | Result | What we get |
|---|---|---|---|---|
| Mercadona | ES | Algolia public search (`7uzjkl1dj0-dsn.algolia.net`) | 200 ✅ | name, package, price, €/kg, photo, product URL |
| Dia | ES | `www.dia.es/api/v1/search-back/search/reduced?q=` | 200 ✅ | name, price, €/kg, discount, photo |
| Consum | ES | `tienda.consum.es/api/rest/V1.0/catalog/product?q=` | 200 ✅ | name, brand, price, unit price, photo |
| REWE | DE | `shop.rewe.de/api/products?search=` (redirects to `www.rewe.de/shop/api/products`) | 200 ⚠️ | name, photo, category path (aisle); **no price** without choosing a market |
| Continente | PT | `www.continente.pt/pesquisa/?q=` | 200 ⚠️ | server-rendered HTML only; product photos present, would need HTML parsing (brittle) |
| Lidl | DE/FR/ES/IT/NL | `www.lidl.<cc>/q/api/search?q=` | 401 ❌ | needs auth |
| Jumbo | NL | `mobileapi.jumbo.com/v17/search` | 403 ❌ | Akamai "Access Denied" |
| Albert Heijn | NL | anonymous token endpoint | 403 ❌ | Akamai "Access Denied" |
| Carrefour | FR | `www.carrefour.fr/s?q=` | 403 ❌ | bot protection |
| Spar / Billa | AT | guessed API paths | 400/404 | not verified (wrong path), not pursued |

Europe-wide fallback verified the same day:
- Open Food Facts full-text search with country + store filters → local-language name, brand, front photo (e.g. Lidl DE Vemondo tofu). No prices; weak for fresh produce and meat.
- Open Prices API → ~350k crowdsourced price records for Germany; freshness varies.

Conclusion: live store data (price + photo) exists for Spain (Mercadona, Dia, Consum) and partially for Germany (REWE: photo + aisle, no price). Everywhere else relies on Open Food Facts + the multilingual ingredient dictionary.
