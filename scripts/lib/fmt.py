"""Render a shopping list as phone-friendly Markdown (paste as-is)."""
import re

from . import data

SEC_ZH = {"produce": "蔬果", "meat": "肉類", "fish": "海鮮", "chilled": "冷藏",
          "bakery": "麵包", "dry": "乾貨・罐頭", "sauces": "調味料", "asian": "亞洲食材",
          "frozen": "冷凍（最後拿）", "?": "其他"}
CONF = {"high": "✓店內實品", "med": "≈參考商品", "low": "?不確定，請看照片確認", "none": "?只有名稱"}
UNIT = {"KILO": "公斤", "KG": "公斤", "kg": "公斤", "LITER": "公升", "LITRO": "公升", "L": "公升",
        "l": "公升", "UNIT": "個", "UNIDAD": "個", "unidad": "個", "ud": "個", "UD": "個", "g": "公克", "ml": "毫升", "Kg": "公斤"}


def unit_zh(s):
    """'€0.567/ud' -> '€0.57/個'; 'KILO' etc. -> Chinese."""
    s = str(s or "")
    m = re.match(r"^€?\s*([\d.,]+)\s*(?:EUR)?\s*/\s*(.+)$", s)
    if not m:
        return s
    try:
        num = f"€{float(m.group(1).replace(',', '.')):.2f}"
    except ValueError:
        num = "€" + m.group(1)
    u = m.group(2).strip()
    u = re.sub(r"^1\s*", "", u)
    return f"{num}/{UNIT.get(u, UNIT.get(u.upper(), u))}"


def size_zh(s):
    """'0.4kg' -> '400 公克', '1.0ud' -> '1 個', '1 L' -> '1 公升'."""
    m = re.match(r"^\s*([\d.,]+)\s*([A-Za-z]+)\s*$", str(s or ""))
    if not m:
        return s
    n, u = float(m.group(1).replace(",", ".")), m.group(2)
    if u.lower() == "kg" and n < 1:
        n, u = n * 1000, "g"
    if u.lower() == "l" and n < 1:
        n, u = n * 1000, "ml"
    num = f"{n:g}"
    return f"{num} {UNIT.get(u, UNIT.get(u.lower(), u))}"


def money(p):
    return f"€{p:.2f}" if isinstance(p, (int, float)) else None


def item_md(it):
    pk = it.get("pick") or {}
    head = f"- [ ] **{it.get('shelf') or pk.get('n') or it['q']}**  {CONF[it['conf']]}"
    if it.get("via"):
        head += f"（{it['via']} 的包裝）"
    line2 = [it.get("zh") or it["q"]]
    if pk.get("n") and pk.get("n") != it.get("shelf"):
        line2.append(pk["n"] + (f"（{pk['b']}）" if pk.get("b") and pk["b"].lower() not in pk["n"].lower() else ""))
    if pk.get("sz"):
        line2.append(size_zh(pk["sz"]))
    if pk.get("promo"):
        line2.append("特價 " + pk["promo"])
    price = money(pk.get("p"))
    line2.append(f"{price}" + (f"（{unit_zh(pk['ref'])}）" if pk.get("ref") else "") if price else "價格：店內為準")
    if pk.get("img"):
        line2.append(f"[看照片]({pk['img']})")
    elif it.get("ref_img"):
        line2.append(f"[參考照，非該店商品]({it['ref_img']})")
    if pk.get("url"):
        line2.append(f"[商品頁]({pk['url']})")
    lines = [head, "  " + " · ".join(line2)]
    line3 = []
    if it.get("trap"):
        line3.append("別拿：" + "、".join(f"{a}＝{b}" if b else a for a, b in it["trap"]))
    if it.get("sub"):
        line3.append("找不到：" + it["sub"])
    if it.get("avail") == "asian_shop":
        line3.append("一般超市少見，建議去亞洲超市")
    if line3:
        lines.append("  " + "｜".join(line3))
    return "\n".join(lines)


def list_md(res):
    groups = {}
    for it in res["items"]:
        groups.setdefault(it.get("sec") or "?", []).append(it)
    out = []
    for sec in data.SEC_ORDER + ["?"]:
        if sec in groups:
            out.append(f"**{SEC_ZH[sec]}**")
            out.extend(item_md(it) for it in groups[sec])
            out.append("")
    priced = [it["pick"]["p"] for it in res["items"]
              if it.get("conf") == "high" and isinstance((it.get("pick") or {}).get("p"), (int, float))]
    if priced:
        out.append(f"有即時價格的 {len(priced)} 項合計 €{sum(priced):.2f}（參考價，實際以店內為準）")
    srcs = sorted({it.get("src") for it in res["items"] if it.get("src")})
    if srcs:
        out.append("資料來源：" + "、".join(srcs))
    if res.get("errs"):
        out.append("查詢失敗：" + "、".join(f"{e['q']}（{e['e']}）" for e in res["errs"]))
    return "\n".join(out).strip()
