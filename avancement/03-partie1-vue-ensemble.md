# 03 – Partie 1 : premier coup d'œil

**Dates** : 17/11/2026
**Participants** : Amine

## Objectif
Explorer les trois sources et produire une vue d'ensemble (*overview first*).

## Réalisé
- Script `viz/prepare_data.py` → `viz/data.js`.
- Page [`viz/index.html`](../viz/index.html) : chiffres clés, évolution des sites demandés et en service, cartes des sites et des alertes, satisfaction par opérateur, problèmes rencontrés, signalements J'alerte.
- Conversion Lambert-93 → WGS84 dans le script (formules IGN), sans dépendance externe.

## Décisions prises
- D3.js v7 chargé depuis un CDN, pages statiques sans serveur.
- Palette unique, mode clair / sombre, infobulles au survol.

## Difficultés rencontrées
- Les alertes J'alerte sont publiées sur une maille hexagonale qui ne suit pas les limites administratives.

## Prochaines étapes
- [x] Calculer les délais réels de mise en service (partie 2).
