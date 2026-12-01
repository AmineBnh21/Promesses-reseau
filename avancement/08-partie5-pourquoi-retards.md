# 08 – Partie 5 : pourquoi certains sites prennent-ils du retard ?

**Dates** : 01/12/2026
**Participants** : Amine

## Objectif
Passer du constat (39 % de retards, partie 2) à l'explication : quelles caractéristiques distinguent les sites livrés en retard ? Sans nouvelle source, uniquement avec les variables déjà présentes dans les fichiers DCC.

## Réalisé
- Script `viz/partie5/prepare_data.py` : il réutilise les statuts de la partie 2 et les croise avec le dernier relevé DCC.
- **Correction des biais de cohorte** : on ne garde que les arrêtés publiés entre le 01/04/2020 et le 30/06/2024, soit 3 339 sites.
  - Après mars 2020, un site déjà en service en 2022 T1 a forcément tenu son échéance : il est compté « à temps ».
  - Jusqu'en juin 2024, l'échéance est passée au dernier relevé : un site non livré est en retard.
  - Les arrêtés plus anciens auraient gonflé le retard, car seuls leurs retardataires restent visibles.
- Taux de retard par facteur, avec intervalles de confiance de Wilson.
- **Régression logistique** (retard vs à temps) avec les 4 facteurs ensemble et la région en contrôle. Effets exprimés en points de pourcentage (effet marginal moyen), et test de sensibilité où les incertains sont comptés en retard.
- Page [`viz/partie5/index.html`](../viz/partie5/index.html) : barres 100 % par facteur, forest plot des effets avec un bouton pour la sensibilité, résumé.
- Lien « Les retards » ajouté dans la navigation des 4 autres pages et sur l'accueil (vignette `assets/img/shot-p5.jpg`).

## Résultats (incertains exclus, 2 272 sites)
- **Site partagé** : +22 pts de risque de retard avec 2 opérateurs, +24 pts avec 3, +15 pts avec 4, par rapport à un site à 1 opérateur.
- **Gros dossier** : +9 pts pour 2 sites, +15 pts pour 3 sites ou plus.
- **Opérateur leader** : Bouygues Telecom est le moins en retard ; Orange +12 pts, SFR +11 pts, Free +8 pts.
- **Relief** (altitude moyenne des POI du dossier, API IGN) : +11 pts entre 600 et 1 000 m, **+18 pts au-dessus de 1 000 m** par rapport à moins de 300 m, à région égale. L'effet tient au test de sensibilité.
- **Région** (contrôle) : Corse 95 %, PACA 79 %, Occitanie 71 % de retards, contre 38 % en Bourgogne-Franche-Comté.
- Les effets du partage du site, des dossiers de 3 sites ou plus et de l'opérateur leader restent significatifs dans le test de sensibilité.

## Décisions prises
- Pas de nouveau jeu de données : les variables utiles sont déjà dans le DCC.
- Effets en points de pourcentage plutôt qu'en rapports de cotes, plus lisibles pour le public visé.

## Limites
- Corrélation, pas causalité. Pouvoir explicatif modeste (pseudo-R² 0,09) : l'essentiel des retards vient de causes non publiées (raccordement, permis, recours).
- Les reports de délai accordés aux opérateurs ne sont pas connus.

## Prochaines étapes
- [x] Relief : altitude des 12 591 POI via l'API altimétrie de l'IGN (`viz/partie5/fetch_altitude.py` → `data/ign_altitude/altitude_poi.csv`). On utilise les POI parce que les sites non livrés n'ont pas de coordonnées.
- [ ] Analyse de survie (Kaplan-Meier / Cox) pour inclure les arrêtés après juin 2024.
- [ ] Ajouter la partie 5 au document de cadrage (tâche « comprendre les retards »).
