"""Partie 4 : la course à la 4G / 5G par opérateur.

Source : ANFR, « Données sur les réseaux mobiles » (observatoire 2G/3G/4G/5G),
une ligne par station et par bande, avec sa date de mise en service (emr_dt).

On reconstitue l'historique à partir d'un seul fichier récent :
  - date 4G d'une station   = première date parmi ses bandes LTE
  - date 5G d'une station   = première date parmi ses bandes 5G NR
  - date 5G 3,5 GHz         = date de sa bande « 5G NR 3500 »
Limite : les stations démontées depuis ne figurent plus dans le fichier.

Usage (depuis la racine du projet) : python viz/partie4/prepare_data.py
"""
import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "data" / "anfr_reseaux_mobiles"
OUT = Path(__file__).resolve().parent / "data.js"

OPS = {"BOUYGUES TELECOM": "Bouygues Telecom", "ORANGE": "Orange", "SFR": "SFR", "FREE MOBILE": "Free"}
OP_LIST = list(OPS.values())
START = pd.Period("2012-01", "M")


def load():
    csvs = sorted(SRC_DIR.glob("observatoireOd_*.csv"))
    if not csvs:
        raise SystemExit(f"Aucun CSV dans {SRC_DIR} : décompresser le zip ANFR d'abord.")
    src = csvs[-1]
    df = pd.read_csv(src, sep=";", dtype=str,
                     usecols=["adm_lb_nom", "sta_nm_anfr", "emr_lb_systeme", "emr_dt", "generation",
                              "sta_nm_dpt", "statut", "coordonnees"])
    df = df[df.adm_lb_nom.isin(OPS)]
    df = df[df.statut.isin(["En service", "Techniquement opérationnel"])]
    dep = df.sta_nm_dpt.str.zfill(3)
    df = df[(dep <= "095") | dep.isin(["02A", "02B"])]  # France métropolitaine
    df["op"] = df.adm_lb_nom.map(OPS)
    df["date"] = pd.to_datetime(df.emr_dt, errors="coerce")
    df = df.dropna(subset=["date"])
    return df, src.name


def month_idx(s):
    return ((s.dt.year - START.year) * 12 + s.dt.month - START.month).clip(lower=0)


def main():
    df, src_name = load()
    last = df.date.max()
    n_months = (last.year - START.year) * 12 + last.month - START.month + 1
    months = [str(START + i) for i in range(n_months)]

    g4 = df[df.generation == "4G"].groupby("sta_nm_anfr").date.min()
    g5 = df[df.generation == "5G"].groupby("sta_nm_anfr").date.min()
    g35 = df[df.emr_lb_systeme == "5G NR 3500"].groupby("sta_nm_anfr").date.min()

    st = df.groupby("sta_nm_anfr").agg(op=("op", "first"), coord=("coordonnees", "first"), dep=("sta_nm_dpt", "first"))
    st["m4"] = month_idx(g4.reindex(st.index))
    st["m5"] = month_idx(g5.reindex(st.index))
    st["m35"] = month_idx(g35.reindex(st.index))
    st = st.dropna(subset=["m4", "m5", "m35"], how="all")

    # ---- séries mensuelles cumulées par opérateur ----
    series = {}
    for key in ["m4", "m5", "m35"]:
        series[key] = {}
        for op in OP_LIST:
            m = st.loc[st.op == op, key].dropna().astype(int)
            counts = m.value_counts().reindex(range(n_months), fill_value=0).sort_index()
            series[key][op] = counts.cumsum().tolist()

    # ---- bandes 5G par opérateur (nombre de stations par bande) ----
    bands = (df[df.generation == "5G"].drop_duplicates(["sta_nm_anfr", "emr_lb_systeme"])
             .groupby(["op", "emr_lb_systeme"]).size().unstack(fill_value=0))
    band_list = ["5G NR 700", "5G NR 2100", "5G NR 3500"]
    bands = {op: {b: int(bands.loc[op].get(b, 0)) for b in band_list} for op in OP_LIST}

    # ---- stations pour la carte : coordonnées projetées sur une grille entière ----
    ll = st.coord.str.split(",", expand=True).astype(float)
    lat, lon = ll[0], ll[1]
    lat0 = math.radians(46.5)
    x = lon * math.cos(lat0)
    x0, x1, y0, y1 = x.min(), x.max(), lat.min(), lat.max()
    W = 1000
    k = W / (x1 - x0)
    H = int(round((y1 - y0) * k))
    st["px"] = ((x - x0) * k).round().astype(int)
    st["py"] = ((y1 - lat) * k).round().astype(int)
    st = st.sort_values("m4", na_position="last")

    def col(s):
        return [int(v) if pd.notna(v) else -1 for v in s]

    data = {
        "source": src_name,
        "date_extraction": last.strftime("%Y-%m-%d"),
        "ops": OP_LIST,
        "months": months,
        "series": series,
        "bands": bands,
        "band_list": band_list,
        "obligations_3500": [{"date": "2022-12", "sites": 3000}, {"date": "2024-12", "sites": 8000},
                             {"date": "2025-12", "sites": 10500}],
        "map": {"w": W, "h": H, "x": col(st.px), "y": col(st.py),
                "op": [OP_LIST.index(o) for o in st.op],
                "m4": col(st.m4), "m5": col(st.m5), "m35": col(st.m35)},
    }
    OUT.write_text("window.DATA4 = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")

    print(f"{len(st)} stations, {n_months} mois ({months[0]} -> {months[-1]}), {OUT.stat().st_size / 1e6:.1f} Mo")
    for key, lab in [("m4", "4G"), ("m5", "5G"), ("m35", "5G 3,5 GHz")]:
        print(lab, {op: series[key][op][-1] for op in OP_LIST})
    print("bandes 5G", bands)


if __name__ == "__main__":
    main()
