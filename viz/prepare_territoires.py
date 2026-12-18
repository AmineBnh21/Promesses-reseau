"""Segmentation territoriale du DCC -> viz/territoires.js (window.TERRITOIRES).

Usage : python viz/prepare_territoires.py   (depuis la racine du projet)
Entrées : data/dispositif_couverture_ciblee/*/*_{POI,sites}.csv
          data/insee/fichier_diffusion_2025.xlsx  (grille de densité, feuille « Maille communale »)
          data/insee/ensemble.xlsx                (populations de référence, feuille « Communes »)
Méthode : un site est rattaché à la commune majoritaire de ses points d'intérêt (id_dossier).
Retard  : site dont l'arrêté a plus de 24 mois à la date d'observation et qui n'est pas en service.
"""
import json, os, re, sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from commune_match import build_index, resolve_any

ROOT = Path(os.environ.get("PROJET_ROOT", HERE.parent))
DCC, INSEE = ROOT / "data" / "dispositif_couverture_ciblee", ROOT / "data" / "insee"
CAT = {"Urbain dense": "Urbain", "Urbain intermédiaire": "Urbain",
       "Rural périurbain": "Rural périurbain", "Rural non périurbain": "Rural non périurbain"}
TAILLES = [(0, 500, "< 500"), (500, 2000, "500–2 000"), (2000, 10000, "2 000–10 000"),
           (10000, 100000, "10 000–100 000"), (100000, 1e12, "> 100 000")]

MOIS = {m: i + 1 for i, m in enumerate("janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split())}

def to_date(s):
    """Accepte 2018-07-08, 08/07/2018 et « 8 juillet 2018 » (anciens fichiers)."""
    def fr(x):
        m = re.match(r"^\s*(\d{1,2})(?:er)?\s+([a-zéû]+)\s+(\d{4})\s*$", str(x).lower())
        return pd.Timestamp(int(m[3]), MOIS[m[2]], int(m[1])) if m and m[2] in MOIS else pd.NaT
    d = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    d = d.fillna(pd.to_datetime(s, format="%d/%m/%Y", errors="coerce"))
    return d.fillna(pd.to_datetime(s.map(fr), errors="coerce"))

# ---- Insee : densité (3 catégories croisées avec les aires d'attraction) + population ----
d = pd.read_excel(INSEE / "fichier_diffusion_2025.xlsx", "Maille communale", header=None, skiprows=5, dtype=str)
d.columns = ["code", "nom", "dens", "libdens", "pmun22", "p1", "p2", "p3", "dens_aav", "libdens_aav", "dens7", "libdens7"]
e = pd.read_excel(INSEE / "ensemble.xlsx", "Communes", header=None, skiprows=8, dtype=str).iloc[:, [2, 5, 7]]
e.columns = ["dep", "com", "pop"]
e["code"] = e["dep"] + e["com"]
d = d.merge(e[["code", "pop"]], on="code", how="left")
d["pop"] = pd.to_numeric(d["pop"]).fillna(pd.to_numeric(d["pmun22"]))
d["cat"] = d["libdens_aav"].map(CAT)
d["taille"] = pd.cut(d["pop"], [t[0] for t in TAILLES] + [TAILLES[-1][1]], right=False,
                     labels=[t[2] for t in TAILLES])
info = d.set_index("code")[["cat", "taille"]]

# ---- Rattachement dossier -> commune (POI du dernier trimestre) ----
idx = build_index(d); valid = set(d["code"]); by_dep = {}
for dep, k in idx: by_dep.setdefault(dep, []).append(k)
poi = pd.read_csv(sorted(DCC.glob("*/*_POI.csv"))[-1], sep=";", dtype=str)
def commune(row):
    ci = row.code_insee
    if isinstance(ci, str) and ci in valid: return ci
    return resolve_any([row.nom_commune, row.nom_dossier], row.insee_dep, idx, valid, by_dep)[0]
poi["c"] = [commune(r) for r in poi.itertuples()]
dossier = poi.dropna(subset=["c"]).groupby("id_dossier")["c"].agg(lambda x: x.value_counts().index[0])

def charge(path, ref):
    s = pd.read_csv(path, sep=";", dtype=str)
    s.columns = [c.strip() for c in s.columns]
    if "id_dossier" not in s or "sites_mes" not in s:
        print(f"  ignoré (colonnes id_dossier / sites_mes absentes) : {path.name}\n  colonnes : {list(s.columns)}")
        return None
    if "date_publication_arrete" not in s:   # anciens fichiers : on reprend la date du dernier trimestre
        s["date_publication_arrete"] = s["id_dossier"].map(DATE_DOSSIER)
    s["c"] = s["id_dossier"].map(dossier)
    for i in s.index[s["c"].isna()]:    # repli : nom de la zone
        dep = str(s.at[i, "insee_dep"]).split(" / ")[0]
        s.at[i, "c"] = resolve_any([s.at[i, "nom_de_la_zone"]], dep, idx, valid, by_dep)[0]
    s = s.join(info, on="c")
    s["mes"] = pd.to_numeric(s["sites_mes"], errors="coerce").fillna(0)
    s["date"] = to_date(s["date_publication_arrete"])
    s["an"] = s["date"].dt.year
    s["echu"] = (s["date"] + pd.DateOffset(months=24)) <= ref
    s["retard"] = s["echu"] & (s["mes"] == 0)
    return s

def agg(s, by):
    g = s.dropna(subset=by).groupby(by, observed=True).agg(n=("c", "size"), echus=("echu", "sum"), retard=("retard", "sum"))
    return g.reset_index().astype({"echus": int, "retard": int}).to_dict("records")

# ---- Évolution trimestrielle de la part de sites en retard par territoire ----
trim = []
files = sorted(DCC.glob("*/*_sites.csv"))
_l = pd.read_csv(files[-1], sep=";", dtype=str)
DATE_DOSSIER = _l.drop_duplicates("id_dossier").set_index("id_dossier")["date_publication_arrete"].to_dict()
for f in files:
    m = re.match(r"(\d{4})_T(\d)", f.name)
    ref = pd.Timestamp(int(m[1]), 3 * int(m[2]), 1) + pd.offsets.MonthEnd(0)
    cur = charge(f, ref)
    if cur is None:
        continue
    for r in agg(cur, ["cat"]):
        trim.append({"t": f"{m[1]} T{m[2]}", **r})
    last, last_label = cur, f"{m[1]} T{m[2]}"

out = {
    "trimestre": last_label,
    "rattachement": {"sites": len(last), "avec_commune": int(last["c"].notna().sum())},
    "categories": agg(last, ["cat"]),
    "tailles": agg(last, ["taille"]),
    "cohortes": agg(last[last["echu"]], ["an", "cat"]),
    "trimestres": trim,
}
(HERE / "territoires.js").write_text("window.TERRITOIRES = " + json.dumps(out, ensure_ascii=False, default=str) + ";\n", encoding="utf-8")
print("OK", out["rattachement"], len(trim), "lignes trimestrielles")