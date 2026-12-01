"""Altitude des points d'intérêt (POI) du DCC, via l'API altimétrie de l'IGN (Géoplateforme).

Pourquoi les POI et pas les sites : les sites non encore livrés n'ont pas de coordonnées
publiées. Les POI (lieux à couvrir définis par l'arrêté) sont localisés pour tous les dossiers,
livrés ou non : on évite ainsi un biais en faveur des sites livrés.

Sortie : data/ign_altitude/altitude_poi.csv  (id_point, id_dossier, lon, lat, altitude_m)
Le fichier sert de cache : seuls les points manquants sont demandés.

API : https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json  (ressource ign_rge_alti_wld)
Usage (depuis la racine du projet) : python viz/partie5/fetch_altitude.py
"""
import json
import math
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DCC = ROOT / "data" / "dispositif_couverture_ciblee"
OUT = ROOT / "data" / "ign_altitude" / "altitude_poi.csv"
API = "https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json"
LOT = 100

# Lambert-93 -> WGS84 (IGN, note ALG0004), même formule que la partie 3
N, C, XS, YS = 0.7256077650532670, 11754255.426096, 700000.0, 12655612.049876
E, LON0 = 0.0818191910428158, math.radians(3)


def l93_to_wgs84(x, y):
    dx, dy = x - XS, YS - y
    r = math.hypot(dx, dy)
    lon = LON0 + math.atan2(dx, dy) / N
    lat_iso = -math.log(r / C) / N
    phi = 2 * math.atan(math.exp(lat_iso)) - math.pi / 2
    for _ in range(10):
        es = E * math.sin(phi)
        phi = 2 * math.atan(((1 + es) / (1 - es)) ** (E / 2) * math.exp(lat_iso)) - math.pi / 2
    return round(math.degrees(lon), 5), round(math.degrees(phi), 5)


def main():
    poi_file = sorted(DCC.glob("*/*_POI.csv"))[-1]
    poi = pd.read_csv(poi_file, sep=";", dtype=str)
    for c in ("x_lambert_93", "y_lambert_93"):
        poi[c] = pd.to_numeric(poi[c].str.replace(",", "."), errors="coerce")
    poi = poi.dropna(subset=["x_lambert_93", "y_lambert_93"]).drop_duplicates("id_point")
    ll = [l93_to_wgs84(x, y) for x, y in zip(poi.x_lambert_93, poi.y_lambert_93)]
    poi["lon"], poi["lat"] = [a for a, _ in ll], [b for _, b in ll]
    poi = poi[["id_point", "id_dossier", "lon", "lat"]]

    done = pd.read_csv(OUT, dtype={"id_point": str, "id_dossier": str}) if OUT.exists() else pd.DataFrame(columns=[*poi.columns, "altitude_m"])
    todo = poi[~poi.id_point.isin(done.id_point)]
    print(f"{poi_file.name} : {len(poi)} POI, {len(todo)} à demander")

    rows = []
    for i in range(0, len(todo), LOT):
        b = todo.iloc[i:i + LOT]
        q = (f"{API}?lon={'|'.join(map(str, b.lon))}&lat={'|'.join(map(str, b.lat))}"
             "&resource=ign_rge_alti_wld&zonly=true")
        for essai in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "promesses-reseau (projet etudiant)"}), timeout=60) as r:
                    z = json.load(r)["elevations"]
                break
            except Exception as e:  # réseau instable : on réessaie
                print("  erreur, nouvel essai :", e)
                time.sleep(3 * (essai + 1))
        else:
            raise SystemExit("API indisponible, relancer plus tard (le cache garde ce qui est déjà fait).")
        rows.append(b.assign(altitude_m=z))
        if (i // LOT) % 20 == 0:
            print(f"  {i + len(b)} / {len(todo)}")
        time.sleep(0.2)

    out = pd.concat([done, *rows], ignore_index=True) if rows else done
    out["altitude_m"] = pd.to_numeric(out.altitude_m, errors="coerce")
    out.loc[out.altitude_m < -500, "altitude_m"] = None  # -99999 = hors couverture
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"OK -> {OUT} ({len(out)} POI, {out.altitude_m.isna().sum()} sans altitude)")


if __name__ == "__main__":
    main()
