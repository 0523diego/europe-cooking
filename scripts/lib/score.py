"""Deterministic product matching: score candidates against a dictionary row."""
import re
import unicodedata

from . import data


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# articles/prepositions in es, de, fr, it, nl, pt — ignored when matching phrases
STOP = set("de del la el los las en con y para al a e o "
           "der die das und mit von fur im in ohne "
           "le les du des et au aux a la sans "
           "di il lo gli con per al alla e "
           "het een van en met voor zonder "
           "do da dos das com sem para ao".split())
_SUFFIXES = ("es", "en", "s", "n", "e")


def _stem(t):
    if len(t) > 4:
        for suf in _SUFFIXES:
            if t.endswith(suf):
                return t[: -len(suf)]
    return t


def toks(s):
    return {_stem(t) for t in norm(s).split() if t not in STOP}


def _contains(name_toks, phrase):
    pt = toks(phrase)
    return bool(pt) and pt <= name_toks


# words that mean "processed" in es, de, fr, it, nl, pt; penalised for fresh ingredients
PROCESSED = {_stem(t) for t in (
    "lata conserva salsa escabeche frito frita rebozado rebozada empanado precocinado "
    "dose konserve sosse eingelegt paniert gebraten "
    "conserve boite sauce pane cuisine "
    "scatola salsa impanato "
    "blik saus gepaneerd "
    "molho panado").split()}


def score(name, row, raw_term=None, fresh=False):
    """Return score, or None when the product is a known trap (must be dropped)."""
    nt = toks(name)
    if fresh and nt & PROCESSED:
        penalty = 3
    else:
        penalty = 0
    if row:
        phrases = [row.get("shelf", "")] + data.split(row.get("query"))
        matched = [p for p in phrases if p and _contains(nt, p)]
        for local, _ in data.traps(row):
            # a trap that is part of a correct name (e.g. 'albahaca' inside 'Albahaca tailandesa')
            # must not drop a product that fully matches that correct name
            if _contains(nt, local) and not any(toks(local) <= toks(p) for p in matched):
                return None
    else:
        phrases = [raw_term or ""]
        matched = [p for p in phrases if p and _contains(nt, p)]
    s = 0
    if matched:
        s += 3
    else:
        best = max((len(toks(p) & nt) / max(len(toks(p)), 1) for p in phrases if p), default=0)
        if best >= 0.5:
            s += 1
    if row:
        s -= 4 * sum(1 for n in data.split(row.get("neg")) if _contains(nt, n))
    return s - penalty


def rank(cands, row, raw_term=None, small_pack=False, fresh=False):
    """Drop traps, score, sort. Each cand gets 's'."""
    out = []
    for c in cands:
        s = score(c.get("n", ""), row, raw_term, fresh)
        if s is None:
            continue
        c["s"] = s
        out.append(c)
    out.sort(key=lambda c: (-c["s"], (c.get("p") or 9e9) if small_pack else 0))
    return out
