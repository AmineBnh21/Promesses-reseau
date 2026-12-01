# 02 – Collecte des données

**Dates** : 15/11 → 16/11/2026
**Participants** : Amine, Miella

## Objectif
Rassembler les données ouvertes qui permettent de confronter les promesses à la réalité.

## Réalisé
- Initialisation du dépôt (commit `7eb7490`).
- Bilans annuels **J'alerte l'Arcep** 2022 → 2025 (`data/jalerte_opendata_bilanannuel/`).
- Observatoire de la **satisfaction client** Arcep / CSA (`data/dataset_satisfaction/`).
- Relevés trimestriels du **Dispositif de couverture ciblée** 2022 T1 → 2026 T2, sites et points d'intérêt (commit `06d54e2`, `data/dispositif_couverture_ciblee/`).
- Note d'architecture en 2 étages : préparation Python hors ligne, puis visualisation D3 avec exploration à plusieurs niveaux ([`IDEAS.md`](../IDEAS.md)).

## Décisions prises
- Recentrer le projet sur la question : **la promesse des 24 mois du DCC est-elle tenue ?** C'est la seule promesse datée et vérifiable dans les données.
- Garder les données brutes dans le dépôt et produire des `data.js` compacts pour le navigateur.

## Difficultés rencontrées
- Formats hétérogènes d'un relevé DCC à l'autre (dates, codes département).
- Coordonnées en Lambert-93, à convertir en WGS84.
- Les sites non livrés n'ont pas de coordonnées.

## Prochaines étapes
- [x] Premier prototype de visualisation.
- [ ] Évaluer les données ANFR (antennes) et les campagnes de mesures de qualité.
