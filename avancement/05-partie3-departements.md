# 05 – Partie 3 : département par département

**Dates** : 17/11/2026
**Participants** : Amine

## Objectif
Répondre aux **tâches 2 et 3** : trouver les départements où la promesse est le moins tenue, et vérifier si les nouveaux sites arrivent là où les usagers se plaignent.

## Réalisé
- Script `viz/partie3/prepare_data.py` : rattachement des sites DCC et des hexagones J'alerte aux départements (test point-dans-polygone), puis rapport à la population (geo.api.gouv.fr).
- Page [`viz/partie3/index.html`](../viz/partie3/index.html) : carte choroplèthe cliquable avec zoom, nuage alertes / 10 000 hab. vs sites / 100 000 hab., panneau de détail (chiffres vs France, délais, sites en attente). Vues liées par le survol et la sélection.
- Mise à jour du README (commit `7c007d8`).

## Décisions prises
- Contours simplifiés `france-geojson` pour garder une page légère.
- Chaque hexagone est rattaché au département qui contient son centre.

## Difficultés rencontrées
- 6 389 alertes localisées sur 7 430, dont 5 903 rattachées à un département.

## Prochaines étapes
- [ ] Peer-review du document de cadrage.
- [ ] Données ANFR : course à la 4G / 5G par opérateur.
