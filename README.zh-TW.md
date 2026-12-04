# europe-cooking（繁體中文說明）

給住在歐洲的人用的煮飯與超市採買 [Claude Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)，最早是為台灣與亞洲家常菜寫的。（[English](README.md)）

## 解決什麼問題

你知道要買**青蔥**，但人在柏林的 Lidl、潘普洛納的 Mercadona 或烏特勒支的 Albert Heijn。標籤是德文、西文或荷文，品牌不認得，旁邊還有長得很像的東西：西班牙的 `cebolleta` 是罐裝醃小洋蔥，德國的 `Lauch` 是韭蔥，法國的 `ciboulette` 是細香蔥。

這個 skill 把「青蔥 豆腐 豬五花」變成可以直接拿去買的清單：**那個國家貨架上的名字、可以點開的照片、別拿什麼、找不到時買什麼**，並依走道順序排好。

## 功能

- **三個分開的階段**：討論菜色 → 超市現場 → 開始煮。確定買好才生食譜（實際使用時，超過一半太早生的食譜到了超市就作廢）。
- **字典驅動的採買清單**：107 種食材 × 6 國（西、德、法、荷、義、葡），含貨架名、搜尋詞、容易拿錯的東西、走道、販售方式（包裝／自助秤重／要開口的櫃檯）、好不好買。
- **有公開資料的地方就用即時資料**：西班牙 Mercadona、Dia、Consum 有即時價格與實品照；德國 REWE 有實品照與走道；其他地方用 [Open Food Facts](https://world.openfoodfacts.org) 社群商品照；生鮮附維基百科參考照。
- **誠實的信心標籤**：✓店內實品／≈參考商品／?不確定／?只有名稱。照片與價格只來自查詢結果，不猜。
- **手機優先的清單頁**：可勾選、點照片放大、「別拿」紅字，以及「問店員」大字卡（顯示當地語言問句）。
- **從實際使用得來的規劃規則**：7 天不重複、蛋白質與菜系輪替、依爐口數排關鍵路徑、先用剩菜、關鍵食材確認。
- **Google Drive 記憶**（偏好、庫存、每月紀錄）、收據照片入庫、無記憶模式。
- **省 token**：`SKILL.md` 約 7 KB，細節放在 `references/`，用到才讀；`shop.py` 直接輸出排好的清單。

## 安裝

- **Claude Code**：把整個資料夾放到 `~/.claude/skills/europe-cooking`。
- **claude.ai**：把資料夾壓縮成 zip，在 設定 → 功能 → Skills 上傳。沒有 Bash 時，skill 會用 `references/lookup-mobile.md` 的網址和字典。

## 限制

- 只用公開、免登入的端點，不帶 cookie、不偽裝瀏覽器。測試時會擋的連鎖（`data/registry.json` 標 `blocked`，例如 Lidl、Albert Heijn、Jumbo、Carrefour）**永遠不會請求**。
- 店家端點不是官方 API，可能會變；`shop.py doctor` 會回報哪些還能用，壞掉時退回只用字典。
- 價格是參考價，以店內為準。
- 西班牙字典來自實際採買；**其他五國是 AI 起草的**（每列 `verified=llm`），需要住在當地的人幫忙確認。

## 貢獻

改貨架名或加「別拿」：編輯 `data/dict/<國家>.tsv`，實際在店裡確認過就把 `verified` 改成 `y`。格式見 `data/README.md`。加國家、加超市、加菜系的方式見英文 README。

## 授權

MIT
