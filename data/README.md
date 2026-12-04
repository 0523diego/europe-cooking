# Data files

The ingredient dictionary is the source of truth. Scripts and SKILL.md read it; nothing else hard-codes shelf names.

## `ingredients-core.tsv` — one row per ingredient, language-independent

| column | meaning |
|---|---|
| `id` | snake_case English id, stable forever (e.g. `green_onion`) |
| `zh` | Traditional Chinese name shown to the user |
| `alias` | other Chinese names, `|`-separated, Traditional only (Simplified input is converted before matching) |
| `en` | English name |
| `kind` | `fresh` (raw produce/meat/fish) · `packaged` (general groceries) · `asian` (Asian-specific packaged goods) |
| `wiki` | English Wikipedia page title; scripts fetch its lead image as a **reference photo** (never presented as the store's product) |

## `dict/<cc>.tsv` — one file per country (ISO 3166-1 alpha-2, lowercase)

Split by **country**, not language: shelf names differ between countries that share a language.
Every `id` must exist in `ingredients-core.tsv`. One row per core id.

| column | meaning |
|---|---|
| `id` | core id |
| `shelf` | the exact wording on shelf labels / packages in that country's mainstream supermarkets |
| `query` | search terms for store APIs and Open Food Facts, `|`-separated, best first, local language |
| `neg` | single words that mean "wrong product" (processed/flavoured variants), `|`-separated; each costs −4 in scoring |
| `trap` | look-alikes people grab by mistake: `local term=中文說明`, `|`-separated; products whose name contains the local term are dropped |
| `sec` | store section, also the shopping-list order: `produce` → `meat` → `fish` → `chilled` → `bakery` → `dry` → `sauces` → `asian` → `frozen` |
| `sold` | `pack` (pre-packed) · `loose` (self-service weighing / per piece) · `counter` (staffed counter, needs to speak) |
| `avail` | in mainstream supermarkets of that country: `common` · `some` (some stores / sometimes) · `asian_shop` (go to an Asian grocery) · `rare` |
| `sub` | substitute if not found: `local term（中文說明）` |
| `note` | short tip in Traditional Chinese (≤40 characters), optional |
| `verified` | `user` (from the original author's real shopping) · `llm` (written by a model, unchecked) · `y` (confirmed by `shop.py verify` or a person in-store) |

Rules for writing rows:
- Shelf names must be what a shopper actually sees, not a dictionary translation. Prefer the mainstream retail wording.
- Put real-world look-alike mistakes in `trap` (e.g. ES `cebolleta`, DE `Lauch`). Only list traps you are confident about.
- Never invent product names, prices or brands. Leave a cell empty rather than guess.
- Chinese text is Traditional Chinese only.

## `registry.json` — countries and chains

`api` values: `live` (price + photo adapter) · `catalog` (photo + aisle, no price) · `planned_html` · `blocked` (tested and refused: **never request, never write an adapter**) · `none` (not tested).
`off_tag` is the store tag in Open Food Facts. `off_count` (optional) is filled by `shop.py verify --off-coverage`.
