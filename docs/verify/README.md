# Dictionary check against Open Food Facts (2026-12-04)

`python3 scripts/shop.py --country <cc> verify` searches Open Food Facts (filtered to that country) with the first search term of every pre-packed, non-fresh row and checks whether a returned product name matches the row. Rows where Open Food Facts itself failed (HTTP 503) are counted as errors, not misses.

| Country | Rows checked | Answered | Matched | Not matched |
|---|---|---|---|---|
| Germany (de) | 53 | 50 | 96% | salted_cod, doubanjiang |
| France (fr) | 53 | 50 | 96% | doubanjiang, sunflower_oil |
| Spain (es) | 53 | 47 | 87% | flour, rice_wine, shaoxing_wine, doubanjiang, sichuan_pepper, curry_roux |
| Netherlands (nl) | 53 | 51 | 82% | dumpling_wrappers, sesame_oil, shaoxing_wine, black_vinegar, doubanjiang, sichuan_pepper, five_spice, miso, sunflower_oil |
| Italy (it) | 53 | 50 | 82% | silken_tofu, butter, oyster_sauce, shaoxing_wine, doubanjiang, five_spice, miso, curry_roux, sunflower_oil |
| Portugal (pt) | 53 | 48 | 77% | dried_shiitake, dumpling_wrappers, oyster_sauce, sesame_oil, rice_wine, black_vinegar, sichuan_pepper, star_anise, gochujang, mirin, curry_roux |

Most unmatched rows are Asian specialty goods that Open Food Facts rarely lists for these countries (most are marked `avail=asian_shop`), so a miss is not proof the shelf name is wrong. Common items that missed (flour, sunflower oil, butter) are worth a look. A match only means a product with that name exists in the country; it does not prove it is the most common shelf wording. In-store checks are still needed (`verified` stays `llm` until then).

Raw results: `<cc>.json`.
