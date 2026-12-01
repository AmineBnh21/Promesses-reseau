# 07 – Partie 4 : la course à la 4G et à la 5G

**Dates** : 01/12/2026
**Participants** : Amine

## Objectif
Ajouter une source indépendante (ANFR) et montrer la compétition entre opérateurs sur la 4G et la 5G. On reste dans le fil rouge des « promesses » grâce aux obligations de la licence 5G.

## Réalisé
- Téléchargement depuis data.gouv du jeu ANFR « Données sur les réseaux mobiles » (`observatoireod-20261126-observatoire-2g-3g-4g-5g.zip`, 19,9 Mo, sha1 vérifié), rangé dans `data/anfr_reseaux_mobiles/`.
- Script `viz/partie4/prepare_data.py` : 816 334 lignes (station × bande) → 128 501 stations en métropole. Pour chaque station : date 4G, date 5G et date 5G 3,5 GHz. Calcul des séries mensuelles cumulées par opérateur, de 2012-01 à 2026-11.
- Page [`viz/partie4/index.html`](../viz/partie4/index.html) :
  - sélecteur 4G / 5G toutes bandes / 5G 3,5 GHz ;
  - bump chart du classement trimestriel des opérateurs ;
  - courbes cumulées avec les marches des obligations 5G (3 000 / 8 000 / 10 500 sites) ;
  - répartition des stations 5G par bande ;
  - carte animée en canvas (128 000 points), filtrable par opérateur et synchronisée avec les courbes.

## Résultats
- 4G : Orange est en tête depuis octobre 2018 (33 132 stations), mais l'écart avec le dernier n'est plus que de 1 918 stations.
- « 5G » toutes bandes : Free est premier (23 897 stations), surtout grâce au 700 MHz (22 674). En **3,5 GHz**, la bande qui apporte le vrai gain de débit, Orange est loin devant (15 145).
- Obligations 3,5 GHz, selon le comptage ANFR : tous les opérateurs dépassent 3 000 fin 2022. **Free est à 7 996 fin 2024** (seuil 8 000) et **SFR à 10 440 fin 2025** (seuil 10 500).

## Décisions prises
- Un seul fichier récent plutôt que des dizaines d'instantanés mensuels : les dates de mise en service suffisent à reconstituer l'historique.
- Carte en canvas plutôt qu'en SVG (plus de 100 000 points).
- En mode « Tous », une seule couleur sur la carte : les 4 couleurs d'opérateurs superposées devenaient illisibles.
- Le CSV décompressé (192 Mo) est ignoré par git ; seul le zip est versionné.

## Limites
- Les stations démontées depuis n'apparaissent plus : le passé est légèrement sous-estimé.
- L'Arcep contrôle les obligations sur les sites ouverts commercialement, pas sur le comptage ANFR. Les écarts de quelques dizaines de sites ne valent donc pas constat de manquement.

## Prochaines étapes
- [ ] Croiser les sites DCC avec les stations ANFR pour vérifier les dates de mise en service de la partie 2.
- [ ] Ajouter la partie 4 au document de cadrage (sources, tâches).
