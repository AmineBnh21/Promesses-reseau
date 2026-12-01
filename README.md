# Promesses réseau

**La promesse des 24 mois est-elle tenue ?** Une enquête en données sur la couverture mobile en France : ce que l'État a exigé des opérateurs, ce qu'ils ont réellement livré, et ce qu'en disent les usagers.

**[Voir le site → aminebnh21.github.io/Promesses-reseau](https://aminebnh21.github.io/Promesses-reseau/)**

[![Page d'accueil de Promesses réseau](assets/img/readme-accueil.jpg)](https://aminebnh21.github.io/Promesses-reseau/)

---

## Le sujet

Avec le **New Deal mobile (2018)**, l'État désigne par arrêté, à travers le *Dispositif de couverture ciblée* (DCC), des zones mal couvertes que les opérateurs doivent équiper. Pour chaque site demandé, ils ont **24 mois** pour le mettre en service.

Promesses réseau reconstitue, site par site, la date réelle de mise en service à partir des relevés trimestriels publiés par l'Arcep, puis la compare à l'échéance. Le projet croise ensuite ce bilan avec les signalements des usagers, la satisfaction client, le déploiement de la 4G et de la 5G, et cherche ce qui explique les retards.

## Résultats clés

| | |
|---|---|
| **5 352** | sites exigés par l'État au 2026 T2, dont **83 %** en service |
| **39 %** | des 3 173 sites livrés depuis 2022 l'ont été **après les 24 mois** (27 % à temps, 34 % incertains) |
| **252** | sites toujours pas livrés alors que l'échéance est dépassée, certains depuis **78 mois** |
| **+22 pts** | de risque de retard pour un site partagé entre deux opérateurs, à facteurs égaux |
| **+18 pts** | de risque de retard au-dessus de 1 000 m d'altitude, par rapport à moins de 300 m |

Les quatre opérateurs sont proches (de 37 % de livraisons en retard pour Bouygues Telecom à 41 % pour SFR). Les alertes mobiles J'alerte l'Arcep ont fortement augmenté en 2025 (7 430, contre 5 915 en 2024), portées par le thème « déploiement des réseaux ».

## Les cinq enquêtes

| Enquête | Ce qu'elle montre |
|---|---|
| [**Premier coup d'œil**](https://aminebnh21.github.io/Promesses-reseau/viz/) | Évolution du dispositif, cartes des sites et des alertes, satisfaction client, signalements J'alerte l'Arcep |
| [**La promesse des 24 mois est-elle tenue ?**](https://aminebnh21.github.io/Promesses-reseau/viz/partie2/) | Délais réels de mise en service, par opérateur ; sites en attente ; déploiement animé trimestre par trimestre |
| [**Département par département**](https://aminebnh21.github.io/Promesses-reseau/viz/partie3/) | Carte cliquable, alertes et sites rapportés à la population, détail du département sélectionné |
| [**La course à la 4G et à la 5G**](https://aminebnh21.github.io/Promesses-reseau/viz/partie4/) | Classement des opérateurs depuis 2012, obligations 5G en 3,5 GHz, bandes de fréquences, carte animée |
| [**Pourquoi ces retards ?**](https://aminebnh21.github.io/Promesses-reseau/viz/partie5/) | Effet du partage du site, de la taille du dossier, de l'opérateur, du relief et de la région, toutes choses égales par ailleurs |

Sur la page d'accueil, la carte des 4 457 sites localisés se recalcule par opérateur, et la liste des sites hors délai est consultable en entier.

## Liens du projet

- **Site en ligne** : https://aminebnh21.github.io/Promesses-reseau/
- **Document de cadrage** : [Wiki du projet](https://github.com/AmineBnh21/Promesses-reseau/wiki/Document-de-cadrage)
- **Cahier d'avancement** : [`avancement/`](avancement/), une fiche par étape
- **Esquisses** : [`esquisses/`](esquisses/)

## Architecture

Le projet fonctionne en deux étages, sans serveur ni base de données :

1. **Préparation des données (Python, hors ligne).** Chaque `prepare_data.py` lit les fichiers bruts de `data/`, nettoie, croise et agrège, puis exporte un `data.js` compact que la page charge directement.
2. **Visualisation (HTML, CSS, D3.js v7).** Une page autonome par enquête, avec filtres, vues liées, infobulles et animations. Une feuille de style commune ([`assets/viz.css`](assets/viz.css)) donne la même charte aux cinq pages.

Le parcours suit le principe de Shneiderman, *« Overview first, zoom and filter, then details on demand »* : la vue nationale, puis le filtre par opérateur et par département, puis le détail site par site.

```
index.html                        page d'accueil (GitHub Pages)
assets/
  viz.css                         charte commune des enquêtes
  accueil.js                      données de la carte et de la liste de l'accueil
  img/, *.webm                    photos, vidéo et captures (sources dans credits.json)
viz/
  index.html, prepare_data.py     partie 1, premier coup d'œil
  partie2/ … partie5/             une enquête par dossier (index.html, data.js, prepare_data.py)
  partie3/geo/                    contours des départements, population des communes
data/
  dispositif_couverture_ciblee/   relevés trimestriels DCC 2022 T1 → 2026 T2
  jalerte_opendata_bilanannuel/   bilans annuels J'alerte l'Arcep 2022 → 2025
  dataset_satisfaction/           observatoire de la satisfaction client (Arcep / CSA)
  anfr_reseaux_mobiles/           stations ANFR (Git LFS)
  ign_altitude/                   altitude des points d'intérêt du DCC
avancement/                       cahier d'avancement
wiki/                             source des pages du Wiki
esquisses/                        esquisses papier et maquettes
```

## Lancer le projet en local

Les pages sont statiques. Le plus simple est de servir le dossier avec un petit serveur local :

```bash
python -m http.server 8000
# puis ouvrir http://localhost:8000/
```

Une connexion internet est nécessaire pour charger D3.js et la police Hanken Grotesk.

### Régénérer les données

Depuis la racine du projet, si les fichiers sources changent :

```bash
python viz/prepare_data.py
python viz/partie2/prepare_data.py
python viz/partie3/prepare_data.py
python viz/partie4/prepare_data.py    # décompresser d'abord le zip de data/anfr_reseaux_mobiles/
python viz/partie5/fetch_altitude.py  # altitude des POI via l'API IGN (cache dans data/ign_altitude/)
python viz/partie5/prepare_data.py    # après la partie 2, dont il réutilise les statuts
```

Dépendances Python : `pandas`, `matplotlib` (tests point-dans-polygone de la partie 3) et `statsmodels` (régression de la partie 5).

## Données

| Source | Contenu | Granularité |
|---|---|---|
| [Arcep, Dispositif de couverture ciblée](https://www.arcep.fr/cartes-et-donnees/suivi-du-new-deal-mobile.html) | Sites demandés par arrêté, statut de déploiement, opérateur leader, coordonnées (Lambert-93) | Trimestrielle, par site ([documentation](data/dispositif_couverture_ciblee/documentation_dcc.md)) |
| Arcep, J'alerte l'Arcep | Signalements des usagers par marché, par thème et sur une maille hexagonale | Annuelle |
| Arcep / CSA, Observatoire de la satisfaction client | Notes de satisfaction par opérateur, problèmes rencontrés | Annuelle ([README](data/dataset_satisfaction/README.md)) |
| [ANFR, Données sur les réseaux mobiles](https://www.data.gouv.fr/datasets/donnees-sur-les-reseaux-mobiles) | Stations 2G à 5G par opérateur et par bande, avec date de mise en service | Par station, extraction du 26/11/2026 |
| [IGN, API altimétrie](https://geoservices.ign.fr/documentation/services/services-geoplateforme/altimetrie) | Altitude des 12 591 points d'intérêt du DCC | Par point |
| [france-geojson](https://github.com/gregoiredavid/france-geojson) | Contours simplifiés des départements | — |
| [geo.api.gouv.fr](https://geo.api.gouv.fr/) | Population des communes, sommée par département | — |

## Méthode et limites

- **Date de mise en service.** Un site garde son `numero_site` d'un relevé à l'autre ; le premier relevé où `sites_mes = 1` donne le trimestre de mise en service.
- **À temps, incertain, en retard.** Ce trimestre est comparé à la date de l'arrêté + 24 mois : *à temps* si même la fin du trimestre reste sous l'échéance, *en retard* si même son début la dépasse, *incertain* sinon.
- **Sites anciens.** Les 1 284 sites déjà en service en 2022 T1 n'ont pas de date connue : ils sont exclus du calcul des délais.
- **Reports de délai.** Les 24 mois sont comptés depuis la publication de l'arrêté ; d'éventuels reports accordés aux opérateurs ne sont pas publiés, donc pas pris en compte.
- **Cartes.** Les sites non livrés n'ont pas de coordonnées publiées : ils manquent sur les cartes, pas dans les chiffres.
- **Partie 5.** Cohorte limitée aux arrêtés du 01/04/2020 au 30/06/2024 pour éviter les biais de survie ; régression logistique avec effets marginaux moyens et test de sensibilité. Il s'agit de corrélations, pas de causes, et le pouvoir explicatif reste modeste (pseudo-R² 0,09).
- **Projection.** La conversion Lambert-93 → WGS84 est faite dans les scripts (formules IGN), sans dépendance externe.

## Feuille de route

- [x] Couverture ciblée : sites demandés et installés (parties 1 à 3)
- [x] Satisfaction client et signalements J'alerte (partie 1)
- [x] Délais de mise en service face aux 24 mois (parties 2 et 3)
- [x] Course à la 4G et à la 5G par opérateur (partie 4)
- [x] Facteurs de retard : partage, dossier, opérateur, relief, région (partie 5)
- [ ] Analyse de survie (Kaplan-Meier, Cox) pour inclure les arrêtés récents
- [ ] Couverture théorique contre mesurée (cartes « Mon réseau mobile » et campagnes de l'Arcep)
- [ ] Zones blanches et grises, zoom à l'échelle de la commune

## Crédits

- **Données** : Arcep, Arcep / CSA, ANFR, IGN, geo.api.gouv.fr, sous licence ouverte.
- **Photographies** : Wikimedia Commons, sous licence CC BY-SA 4.0 ; vidéo du bandeau dans le domaine public (CC0). Auteurs et pages sources dans [`assets/credits.json`](assets/credits.json).
- **Réalisation** : Amine Benhamaid.
