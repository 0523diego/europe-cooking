# 沒有 Bash 時怎麼查（claude.ai 手機等）

用網頁抓取工具直接 GET 下面的網址。`{q}` 用字典 `data/dict/<cc>.tsv` 的 `query` 第一個詞，記得 URL 編碼（空格寫 `%20`）。整張清單最多查 8 項，其他只用字典。任何一條抓取失敗，就退回只用字典：給 `shelf`（貨架名）、`trap`（別拿）、`sub`（找不到時換什麼），標「?只有名稱」。

## 有即時價格＋實品照（registry `api: live`）

**Mercadona（es）**
`https://7uzjkl1dj0-dsn.algolia.net/1/indexes/products_prod_4315_es?query={q}&hitsPerPage=6&x-algolia-application-id=7UZJKL1DJ0&x-algolia-api-key=9d8f2e39e90df472b4f2e559a116fe17`
讀 `hits[]`：`display_name`（貨架名）、`price_instructions.unit_price`（€）、`price_instructions.reference_price`＋`reference_format`（每公斤單價）、`thumbnail`（照片）、`share_url`。
（Mercadona 網站前端公開的搜尋金鑰，非官方 API，可能失效。）

**Dia（es）**
`https://www.dia.es/api/v1/search-back/search/reduced?q={q}&page=0`
讀 `search_items[]`：`display_name`、`prices.price`、`prices.price_per_unit`＋`prices.measure_unit`（KILO＝公斤、UNIDAD＝個）、`prices.discount_percentage`、`image`（前面加 `https://www.dia.es`）。

**Consum（es）**
`https://tienda.consum.es/api/rest/V1.0/catalog/product?q={q}&limit=6`
讀 `products[]`：`productData.name`、`productData.brand.name`、`priceData.prices[0].value.centAmount`（€，名稱雖叫 cent 但已是歐元）、`productData.imageURL`、`productData.url`。

## 有實品照＋走道分類，沒有價格（`api: catalog`）

**REWE（de）**
`https://www.rewe.de/shop/api/products?search={q}&objectsPerPage=6`
讀 `_embedded.products[]`：`productName`、`media.images[0]._links.self.href`（照片）、`_embedded.categoryPath`（走道）。價格寫「店內為準」。

## 其他連鎖：Open Food Facts（社群資料，全歐洲）

`https://world.openfoodfacts.org/cgi/search.pl?search_terms={q}&tagtype_0=countries&tag_contains_0=contains&tag_0={country}&tagtype_1=stores&tag_contains_1=contains&tag_1={store}&json=1&page_size=3&fields=product_name,brands,image_front_small_url,code`

- `{country}`：spain、germany、france、netherlands、italy、portugal。
- `{store}`：registry 裡該連鎖的 `off_tag`（例如 lidl、aldi、albert-heijn）。查不到就拿掉 `tagtype_1` 那三個參數，只篩國家。
- 讀 `products[]`：`product_name`、`brands`、`image_front_small_url`。
- 一律標「≈參考商品」或「?不確定」，沒有價格。OFF 限流每分鐘 10 次，不要連續狂查。
- 生鮮散裝（字典 `sold` 是 loose 或 counter）不要查 OFF，它沒有收錄。

## 參考照（生鮮、查不到時）

`https://en.wikipedia.org/api/rest_v1/page/summary/{wiki}`（`{wiki}` 是 `data/ingredients-core.tsv` 的 `wiki` 欄）→ 讀 `thumbnail.source`，標「參考照，非該店商品」。

## registry 標 `blocked` 的連鎖

測過會擋（例如 Lidl、Albert Heijn、Jumbo、Carrefour），**永遠不要請求**，直接走 Open Food Facts 和字典。
