# europe-cooking

A [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that plans home-cooked meals and builds supermarket shopping lists for people living in Europe — written first for Taiwanese and other Asian home cooks. ([繁體中文說明](README.zh-TW.md))

## The problem

You know you need **green onions**. But you are in a Lidl in Berlin, a Mercadona in Pamplona or an Albert Heijn in Utrecht. The label is in German, Spanish or Dutch, the brands are new, and the look-alike next to it is the wrong thing: in Spain `cebolleta` is a jar of pickled onions, in Germany `Lauch` is leek, in France `ciboulette` is chives.

This skill turns "青蔥 豆腐 豬五花" into a list you can shop from: **the exact shelf name in that country, a photo you can tap, what not to grab, and what to buy if it is out of stock**, grouped in aisle order.

```
**蔬果**
- [ ] **Cebollas tiernas**  ✓店內實品
  青蔥 · 1 個 · €1.70（€0.57/個） · [看照片](…) · [商品頁](…)
  別拿：cebolleta＝玻璃罐醃小洋蔥、puerro＝韭蔥｜找不到：cebolla（少了蔥香）
```

## What it does

- **Three time-separated phases**: plan the meal → in the store → start cooking. No recipe is generated until you have actually bought the food (in real use, more than half of early recipes were wasted once plans changed at the shelf).
- **Shopping list built from a dictionary**: 107 ingredients × 6 countries (ES, DE, FR, NL, IT, PT) with local shelf names, search terms, look-alike traps, aisle, how the item is sold (pre-packed, loose, staffed counter) and how available it is.
- **Live product data where it is public**: real prices and photos from Mercadona, Dia and Consum (Spain); photos and aisle from REWE (Germany); community product photos from [Open Food Facts](https://world.openfoodfacts.org) everywhere else; Wikipedia reference photos for fresh produce.
- **Honest confidence labels**: ✓ in-store product · ≈ reference product (other chain or community data) · ? unsure · ? name only. Photos and prices only come from lookups, never from guesses.
- **Phone-first list**: a page with checkboxes, tap-to-enlarge photos, red "don't grab" warnings and an **ask-staff card** that shows the question in the local language in large text.
- **Meal planning rules from real use**: no repeats within 7 days, protein and cuisine rotation, stove/oven scheduling by critical path, leftovers first, key-ingredient checks ("this dish is not the same without Thai basil — do you have it?").
- **Memory in Google Drive** (preferences, pantry, monthly history), receipt photo → pantry, and a no-memory mode.
- **Token-lean**: `SKILL.md` is ~7 KB; details live in `references/` and load only in the phase that needs them; `shop.py` returns a ready-to-paste list.

## Install

- **Claude Code**: copy this folder to `~/.claude/skills/europe-cooking`.
- **claude.ai**: zip the folder and upload it under Settings → Capabilities → Skills. Without Bash, the skill uses `references/lookup-mobile.md` (plain GET URLs) and the dictionary.

Then just talk to Claude: "今天晚餐吃什麼？", "幫我列買菜清單", "I'm at REWE and can't find green onions".

## The `shop.py` CLI (Python 3 standard library + curl, no dependencies)

```bash
python3 scripts/shop.py --country es --chain mercadona list 青蔥 豆腐 豬五花 --format md
python3 scripts/shop.py --country de --chain rewe list 豆腐 "=Frühlingszwiebeln" --format html > list.html
python3 scripts/shop.py --country fr resolve 青蔥            # dictionary only, offline
python3 scripts/shop.py --country nl chains                  # which chains give what data
python3 scripts/shop.py doctor                               # health check of every live source
```

## Data sources and limits

| Country | Live prices + photos | Photos + aisle, no price | Everything else |
|---|---|---|---|
| Spain | Mercadona, Dia, Consum | | Open Food Facts + dictionary |
| Germany | | REWE | Open Food Facts + dictionary |
| France, Netherlands, Italy, Portugal | | | Open Food Facts + dictionary |

- Only public, no-login endpoints are used, with no cookies and no browser disguise. Chains that refused plain requests when tested (`blocked` in `data/registry.json`: e.g. Lidl, Albert Heijn, Jumbo, Carrefour) are **never requested**. See `docs/endpoint-probe-2026-12-04.md`.
- The store endpoints are not official APIs and may change; `shop.py doctor` reports which still work, and the skill falls back to the dictionary.
- Prices are reference prices; in-store prices and offers may differ.
- The Spain dictionary comes from real shopping. **The other five countries were drafted with an AI model** (`verified=llm` in each row) and need checking by people who shop there.
- Product data and images from Open Food Facts are available under the Open Database License / CC BY-SA. Reference photos come from Wikipedia/Wikimedia Commons under their respective licenses.

## Contributing

- **Fix a shelf name or add a trap**: edit `data/dict/<country>.tsv` and set `verified` to `y` if you checked it in a store. Schema: `data/README.md`.
- **Add a country**: add `data/dict/<cc>.tsv` (one row per id in `data/ingredients-core.tsv`), `references/countries/<cc>.md` (template in `_TEMPLATE.md`) and an entry in `data/registry.json`.
- **Add a supermarket**: only for a public, no-login endpoint. Add `scripts/adapters/<chain>.py` (`get_url` + `parse`), set the chain to `live` or `catalog` in the registry, and add a canary to `shop.py doctor`.
- **Add a cuisine** (Korean, Indian, …): add `references/cuisine-profiles/<cuisine>.md`.

```bash
python3 -m unittest discover -s tests -t .         # offline data and matching tests
LIVE=1 python3 -m unittest discover -s tests -t . -p test_live.py   # network canaries
```

## Credits

Started as `spain-cooking`, a skill a Taiwanese student in Spain built for their own kitchen. This version was built with Claude Code: Claude Opus helped plan the architecture and Claude Sonnet wrote the code, with product decisions made by the author.

## License

MIT
