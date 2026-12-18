import re, unicodedata, difflib
import pandas as pd

def norm(x):
    x = unicodedata.normalize("NFD", str(x).upper())
    x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    x = x.replace("’", "'").replace("ST ", "SAINT ").replace("STE ", "SAINTE ")
    x = re.sub(r"^ST[- ]", "SAINT ", x); x = re.sub(r"^STE[- ]", "SAINTE ", x)
    return re.sub(r"[^A-Z0-9]+", " ", x).strip()

def variants(raw):
    """Génère des clés candidates à partir d'un nom de commune brut du fichier DCC."""
    raw = str(raw)
    m = re.search(r"\((\d{5}|2[AB]\d{3})\)", raw)
    code = m.group(1) if m else None
    base = re.sub(r"\([^)]*\)", lambda g: g.group(0) if re.fullmatch(r"\((LE|LA|LES|L'|L)\)", g.group(0).upper()) else "", raw).strip()
    out = []
    art = re.match(r"^(.*?)\s*\((LE|LA|LES|L'|L)\)\s*$", base, flags=re.I)
    if art:
        a = art.group(2); out.append(a + ("" if a.endswith("'") else " ") + art.group(1))
    base = re.sub(r"\s*\((LE|LA|LES|L'|L)\)", "", base, flags=re.I)
    out.append(base)
    for sep in (" - ", " ET ", "/"):          # communes fusionnées : on tente chaque partie
        if sep in base.upper():
            out += re.split(sep, base, flags=re.I)
    ks = []
    for v in out:
        k = norm(v)
        for kk in (k, re.sub(r"^(LE|LA|LES|L) ", "", k), k.replace(" ", "")):
            if kk and kk not in ks: ks.append(kk)
    return code, ks

def build_index(d):
    idx = {}
    for code, nom in zip(d["code"], d["nom"]):
        dep = code[:3] if code.startswith("97") else code[:2]
        k = norm(nom)
        for kk in (k, re.sub(r"^(LE|LA|LES|L) ", "", k), k.replace(" ", "")):
            idx.setdefault((dep, kk), set()).add(code)
    return idx

def resolve(raw, dep, idx, valid, by_dep):
    code, ks = variants(raw)
    if code and code in valid: return code, "code"
    for k in ks:
        c = idx.get((dep, k))
        if c and len(c) == 1: return next(iter(c)), "nom"
    for k in ks[:1]:
        cand = difflib.get_close_matches(k, by_dep.get(dep, []), n=1, cutoff=0.9)
        if cand:
            c = idx.get((dep, cand[0]))
            if c and len(c) == 1: return next(iter(c)), "approx"
    return None, None

def resolve_any(raws, dep, idx, valid, by_dep):
    """Essaie le nom brut, puis le contenu des parenthèses (ex. « GLACIER (CHAMONIX) »)."""
    cands = []
    for raw in raws:
        if isinstance(raw, str):
            cands.append(raw)
            for g in re.findall(r"\(([^)]+)\)", raw):
                if not re.fullmatch(r"\d{5}|LE|LA|LES|L'|L", g.strip(), flags=re.I):
                    cands += [x for x in re.split(r"\s+ET\s+|,", g, flags=re.I)]
    for c in cands:
        r = resolve(c, dep, idx, valid, by_dep)
        if r[0]: return r
    return None, None
