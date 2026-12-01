"""Partie 5 : pourquoi certains sites DCC prennent-ils du retard ?

Entrées :
  - viz/partie2/data.js   statut de chaque site (lancer viz/partie2/prepare_data.py avant)
  - dernier relevé DCC     variables explicatives (opérateurs, dossier, opérateur leader, région)

Correction des biais de cohorte :
  On ne garde que les arrêtés publiés entre le 01/04/2020 et le 30/06/2024 :
  - après le 31/03/2020 : un site déjà en service au relevé 2022 T1 a forcément tenu
    son échéance (arrêté + 24 mois > 31/03/2022) -> compté « à temps » ;
  - jusqu'au 30/06/2024 : l'échéance est passée au dernier relevé (2026 T2), donc un site
    non livré est forcément « en retard ».
  Avant 2020, les sites livrés avant 2022 n'ont pas de date : seuls les retardataires
  restent visibles, ce qui gonflerait artificiellement le retard.

Modèle : régression logistique « en retard » vs « à temps » (incertains exclus), avec
toutes les variables ensemble + la région en contrôle. Effets exprimés en points de
pourcentage (effet marginal moyen). Sensibilité : même modèle en comptant les incertains
comme en retard.

Usage (depuis la racine du projet) : python viz/partie5/prepare_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DCC = ROOT / "data" / "dispositif_couverture_ciblee"
OUT = HERE / "data.js"
OPS = {"20801": "Orange", "20810": "SFR", "20815": "Free", "20820": "Bouygues Telecom"}
DEBUT, FIN = pd.Timestamp("2020-04-01"), pd.Timestamp("2024-06-30")


def load():
    txt = (ROOT / "viz" / "partie2" / "data.js").read_text(encoding="utf-8")
    st = pd.DataFrame(json.loads(txt.split("=", 1)[1].strip().rstrip(";"))["sites"])
    st["arrete"] = pd.to_datetime(st.arrete)
    last = sorted(DCC.glob("*/*_sites.csv"))[-1]
    df = pd.read_csv(last, sep=";", dtype=str)
    df = df.merge(st[["id", "statut", "arrete", "delai_min", "delai_max"]], left_on="numero_site", right_on="id")
    df = df[(df.arrete >= DEBUT) & (df.arrete <= FIN)].copy()

    df["issue"] = df.statut.map({"a_temps": "a_temps", "avant_2022": "a_temps", "incertain": "incertain",
                                 "en_retard": "en_retard", "attente_retard": "en_retard"})
    df = df.dropna(subset=["issue"])
    n_ops = df[list(OPS)].astype(int).sum(axis=1)
    df["nb_ops"] = n_ops.map({1: "1 opérateur", 2: "2 opérateurs", 3: "3 opérateurs", 4: "4 opérateurs"})
    taille = df.groupby("id_dossier").numero_site.transform("count")
    df["dossier"] = taille.clip(upper=3).map({1: "1 site", 2: "2 sites", 3: "3 sites ou plus"})
    df["op"] = df.op_leader.map(OPS)
    df["cohorte"] = np.where(df.arrete < "2021-01-01", "2020", df.arrete.dt.year.astype(str))
    df["region"] = df.region.str.split("/").str[0].str.strip().str.title()  # zones à cheval : 1re région citée
    # relief : altitude moyenne des POI du dossier (IGN), disponible pour les sites livrés ou non
    alt = pd.read_csv(ROOT / "data" / "ign_altitude" / "altitude_poi.csv", dtype={"id_dossier": str})
    alt = alt.groupby("id_dossier").altitude_m.mean()
    df["altitude_m"] = df.id_dossier.map(alt)
    df["altitude"] = pd.cut(df.altitude_m, [-1e4, 300, 600, 1000, 1e5], right=False,
                            labels=["moins de 300 m", "300 à 600 m", "600 à 1 000 m", "1 000 m et plus"]).astype(object)
    df = df.dropna(subset=["altitude"])
    return df.dropna(subset=["nb_ops", "op"]), last.name


FACTEURS = [
    ("nb_ops", "Opérateurs qui partagent le site", ["1 opérateur", "2 opérateurs", "3 opérateurs", "4 opérateurs"]),
    ("dossier", "Sites demandés dans le même dossier", ["1 site", "2 sites", "3 sites ou plus"]),
    ("op", "Opérateur leader", ["Bouygues Telecom", "Orange", "SFR", "Free"]),
    ("cohorte", "Année de l'arrêté", ["2020", "2021", "2022", "2023"]),
    ("altitude", "Altitude de la zone à couvrir", ["moins de 300 m", "300 à 600 m", "600 à 1 000 m", "1 000 m et plus"]),
]


def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(float(c - h), 4), round(float(c + h), 4)]


def tableaux(df):
    out = {}
    d = df[df.issue != "incertain"]
    regions = (d.assign(r=d.issue == "en_retard").groupby("region").r.mean().sort_values(ascending=False).index.tolist())
    for col, titre, niveaux in FACTEURS + [("region", "Région (variable de contrôle du modèle)", regions)]:
        rows = []
        for lv in niveaux:
            s = df[df[col] == lv]
            if s.empty:
                continue
            n = len(s)
            k = {i: int((s.issue == i).sum()) for i in ["a_temps", "incertain", "en_retard"]}
            tranches = k["a_temps"] + k["en_retard"]
            rows.append({"niveau": lv, "n": n, **k,
                         "taux_tranches": round(k["en_retard"] / tranches, 4) if tranches else None,
                         "ic": wilson(k["en_retard"], tranches)})
        out[col] = {"titre": titre, "lignes": rows}
    return out


def modele(df, incertain_en_retard):
    d = df if incertain_en_retard else df[df.issue != "incertain"]
    d = d.assign(y=(d.issue != "a_temps").astype(int))
    terms = " + ".join(f"C({c}, Treatment('{lv[0]}'))" for c, _, lv in FACTEURS) + " + C(region)"
    fit = smf.logit("y ~ " + terms, data=d).fit(disp=0)
    me = fit.get_margeff(at="overall", dummy=True).summary_frame()
    effets = []
    for col, titre, niveaux in FACTEURS:
        for lv in niveaux[1:]:
            key = f"C({col}, Treatment('{niveaux[0]}'))[T.{lv}]"
            if key in me.index:
                r = me.loc[key]
                effets.append({"facteur": col, "niveau": lv, "ref": niveaux[0],
                               "pp": round(r["dy/dx"] * 100, 1),
                               "lo": round(r["Conf. Int. Low"] * 100, 1), "hi": round(r["Cont. Int. Hi."] * 100, 1),
                               "p": round(float(r["Pr(>|z|)"]), 4)})
    return {"n": int(len(d)), "taux_base": round(d.y.mean(), 4), "pseudo_r2": round(fit.prsquared, 3), "effets": effets}


def main():
    df, src = load()
    cnt = df.issue.value_counts().to_dict()
    data = {
        "source": src,
        "periode": [DEBUT.strftime("%d/%m/%Y"), FIN.strftime("%d/%m/%Y")],
        "n": int(len(df)),
        "issues": {k: int(v) for k, v in cnt.items()},
        "facteurs": tableaux(df),
        "modele": modele(df, False),
        "sensibilite": modele(df, True),
    }
    OUT.write_text("window.DATA5 = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"{len(df)} sites ({cnt}) -> {OUT}")
    for col, f in data["facteurs"].items():
        print(f"\n{f['titre']}")
        for r in f["lignes"]:
            print(f"  {r['niveau']:<18} n={r['n']:<5} retard (tranchés) {r['taux_tranches']:.0%}  IC {r['ic']}")
    for nom in ["modele", "sensibilite"]:
        m = data[nom]
        print(f"\n{nom} : n={m['n']} base={m['taux_base']:.0%} pseudo-R2={m['pseudo_r2']}")
        for e in m["effets"]:
            print(f"  {e['niveau']:<18} vs {e['ref']:<16} {e['pp']:+6.1f} pts [{e['lo']:+.1f} ; {e['hi']:+.1f}] p={e['p']}")


if __name__ == "__main__":
    main()
