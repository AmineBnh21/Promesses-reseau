# Document de cadrage – Promesses réseau

> Dépôt : [AmineBnh21/Promesses-reseau](https://github.com/AmineBnh21/Promesses-reseau) · Site : [amineBnh21.github.io/Promesses-reseau](https://aminebnh21.github.io/Promesses-reseau/) · [Cahier d'avancement](https://github.com/AmineBnh21/Promesses-reseau/tree/main/avancement)

## 1. Problème abordé et besoin

En 2018, l'État et les quatre opérateurs mobiles ont signé le **New Deal mobile** : en échange d'avantages sur leurs fréquences, les opérateurs s'engagent à améliorer la couverture du territoire. Le principal outil est le **Dispositif de couverture ciblée (DCC)** : chaque année, des arrêtés désignent des zones mal couvertes, et l'opérateur désigné a **24 mois** pour y mettre un site en service. L'Arcep publie l'état d'avancement chaque trimestre, mais sous forme de fichiers bruts site par site : il est impossible de savoir, sans les croiser, si ce délai est réellement respecté, qui est en retard, et où. En parallèle, les utilisateurs signalent leurs problèmes sur la plateforme *J'alerte l'Arcep* et répondent à l'observatoire de la satisfaction. Notre projet répond au besoin de **rendre vérifiable une promesse publique** : reconstituer les délais réels de mise en service, les comparer à l'engagement des 24 mois, et les confronter au ressenti des utilisateurs, territoire par territoire.

## 2. Public cible et tâches

**Public principal** : citoyens et élus locaux des territoires ruraux, directement concernés par le DCC, qui veulent savoir où en est la couverture de leur département sans manipuler de fichiers CSV. **Public secondaire** : journalistes et étudiants intéressés par la régulation des télécoms.

**Trois tâches que la visualisation permet d'effectuer :**

1. **Mesurer si la promesse des 24 mois est tenue**, globalement et par opérateur.
   *Ex. : « Quelle part des sites livrés depuis 2022 l'a été en retard ? Quel opérateur fait le moins bien ? »*
2. **Identifier les départements où la promesse est le moins tenue**, et lister les sites encore en attente au-delà de l'échéance.
   *Ex. : « Dans mon département, combien de sites sont en retard, et depuis combien de mois ? »*
3. **Vérifier si les nouveaux sites arrivent là où les usagers se plaignent**, en croisant sites DCC et alertes rapportés à la population.
   *Ex. : « Les départements qui signalent le plus de problèmes mobiles reçoivent-ils plus de sites ? »*

**Pourquoi ces tâches** : elles correspondent aux trois questions qu'un usager ou un élu se pose naturellement (*la promesse est-elle tenue ? chez moi ? est-ce que ça règle les vrais problèmes ?*). Elles ne sont pas réalisables avec les publications officielles actuelles, qui donnent des totaux mais ni délai par site, ni croisement avec les signalements. Elles suivent aussi une progression du général au particulier (national, puis départemental, puis site par site).

## 3. Sources de données

| Source | Intérêt principal | Limites |
|---|---|---|
| **Arcep – Dispositif de couverture ciblée** (relevés trimestriels 2022 T1 → 2026 T2, par site) | Date de l'arrêté, opérateur, statut de déploiement, coordonnées. En suivant chaque `numero_site` d'un relevé à l'autre, on reconstitue le **trimestre de mise en service**. | Précision au trimestre seulement ; sites en service avant 2022 sans date ; coordonnées publiées uniquement pour les sites en service ; formats de date et de code département hétérogènes selon les fichiers ; reports de délai éventuels non publiés. |
| **Arcep – J'alerte l'Arcep** (bilans annuels 2022 → 2025) | Signalements d'utilisateurs par marché (fixe / mobile), par thème, et localisés sur une maille hexagonale. | Données déclaratives (biais de participation) ; une partie des alertes n'est pas localisée (6 389 sur 7 430 en 2025) ; maille hexagonale qui ne suit pas les limites administratives. |
| **Arcep / CSA – Observatoire de la satisfaction client** | Notes de satisfaction par opérateur et problèmes rencontrés, 2021 → 2025. | Échelle nationale uniquement, impossible à croiser par département. |
| **france-geojson** (contours des départements) | Fond de carte léger pour la carte cliquable. | Contours simplifiés, approximatifs en limite. |
| **geo.api.gouv.fr** (population des communes) | Population officielle par département pour rapporter sites et alertes à l'habitant. | Population légale, décalée de quelques années. |

**Fusion des sources** : oui. Les sites DCC (convertis de Lambert-93 en coordonnées GPS) et les hexagones J'alerte sont rattachés à un département par test point-dans-polygone, puis rapportés à la population. Les relevés DCC trimestriels sont fusionnés entre eux via l'identifiant de site.

**Plan de secours** :
- site sans coordonnées → rattachement par le code département déclaré dans le fichier ;
- date de mise en service imprécise → classement en intervalle (*à temps / incertain / en retard*) plutôt qu'une date inventée ;
- alertes non localisées → utilisées seulement dans les totaux nationaux ;
- si une source complémentaire envisagée (antennes ANFR, mesures de qualité) s'avère inexploitable, le cœur du projet (DCC + J'alerte) reste autonome.

## 4. Travaux connexes et inspirations

| Travail | Points forts | Ce qui peut être amélioré |
|---|---|---|
| **Arcep – Tableau de bord du New Deal mobile** ([arcep.fr](https://www.arcep.fr/cartes-et-donnees/suivi-du-new-deal-mobile.html)) | Source officielle, mise à jour trimestrielle, chiffres agrégés clairs. | Ne montre pas les délais réels par rapport aux 24 mois ; peu interactif ; aucun croisement avec les signalements. |
| **Arcep – Mon réseau mobile** ([monreseaumobile.arcep.fr](https://monreseaumobile.arcep.fr)) | Cartes de couverture et de qualité de service très détaillées, comparaison par opérateur. | Vue « photo » à un instant donné : pas d'évolution dans le temps ni de lien avec les engagements des opérateurs. |
| **ANFR – Cartoradio** ([cartoradio.fr](https://www.cartoradio.fr)) | Localisation exhaustive des antennes et de leurs technologies. | Outil de consultation point par point ; pas de vue d'ensemble ni de lecture temporelle. |
| **Gapminder / Hans Rosling** (*Trendalyzer*) | L'animation dans le temps rend une évolution lisible et marquante. | Le mouvement seul ne permet pas une lecture précise : nous ajoutons une courbe synchronisée et un curseur manipulable. |
| **Shneiderman (1996), *The Eyes Have It*** | Le mantra *overview first, zoom and filter, then details on demand* structure tout notre parcours. | Principe général, à adapter : nous l'appliquons avec des vues liées (carte ↔ nuage de points ↔ détail). |
| **Bostock, Ogievetsky, Heer (2011), *D3: Data-Driven Documents*** | Base technique de nos visualisations : liaison données–DOM, transitions, projections. | – (référence technique) |

## 5. Organisation du groupe

> À compléter par le groupe.

- **Communication** : *(ex. : groupe Discord / WhatsApp pour l'échange rapide, issues GitHub pour suivre les tâches, pull requests pour la relecture du code)*
- **Sessions de travail hors séances** : *(ex. : une session par semaine, le … de … h à … h, jusqu'à la soutenance du …)*
- **Répartition des rôles** (non exclusifs, chacun contribue au code et à la conception) :

| Rôle | Responsable principal | Exemples de tâches |
|---|---|---|
| Nettoyage et préparation des données | … | scripts `prepare_data.py`, calcul des délais, conversion Lambert-93, rattachement aux départements |
| Développement D3 | … | graphiques, carte cliquable, animation, vues liées |
| Design | … | palette, mise en page, esquisses, accessibilité (mode sombre, légendes) |
| Documentation | … | README, wiki, méthode et limites, préparation de la soutenance |

## 6. Esquisses initiales

**Brainstorming papier du 13/11** : liste des pistes, avant le recentrage sur le New Deal mobile et la promesse des 24 mois.

![Esquisse papier du brainstorming du 13/11](https://raw.githubusercontent.com/AmineBnh21/Promesses-reseau/main/esquisses/2026-11-13_brainstorm.jpg)

> À ajouter : photos des esquisses papier des pages 2 et 3 dans le dossier `esquisses/` du dépôt.

**Maquettes des trois pages.** Le parcours est découpé en trois pages, du général au particulier :

**Page 1 – Vue d'ensemble** : chiffres clés, évolution des sites demandés vs mis en service, cartes des sites et des alertes, satisfaction par opérateur.

```
┌──────────┬──────────┬──────────┬──────────┐
│ 5 352    │  83 %    │ 7 430    │  8,0/10  │   ← chiffres clés
│ demandés │ en serv. │ alertes  │ satisf.  │
├──────────┴──────────┼──────────┴──────────┤
│ courbe demandés /   │ top départements    │
│ en service 2022→26  │ (barres empilées)   │
├─────────────────────┼─────────────────────┤
│ carte des sites     │ carte des alertes   │
└─────────────────────┴─────────────────────┘
```

**Page 2 – La promesse des 24 mois est-elle tenue ?** (tâche 1)

```
[ Tous | Orange | SFR | Bouygues | Free ]        ← filtre opérateur
┌─────────────────────────────┬───────────────┐
│ histogramme des délais      │ % à temps /   │
│        ┊ 24 mois            │ en retard     │
│   ▂▄▆█▇┊▅▃▂                 │ par opérateur │
├─────────────────────────────┴───────────────┤
│ carte animée  ▶ ━━━━━●━━━━ 2024 T3          │
│ + courbe synchronisée (curseur cliquable)   │
└─────────────────────────────────────────────┘
```

**Page 3 – Département par département** (tâches 2 et 3)

```
[ indicateur : % en retard ▾ ]
┌──────────────────────┬──────────────────────┐
│ carte choroplèthe    │ nuage : alertes/10k  │
│ clic → zoom sur le   │ vs sites/100k        │
│ département + sites  │ (survol lié à carte) │
├──────────────────────┴──────────────────────┤
│ détail : chiffres vs France, délais,        │
│ liste des sites en attente hors délai       │
└─────────────────────────────────────────────┘
```

## 7. Choix techniques

- **Préparation des données** : Python + pandas, hors ligne. Chaque partie a un script `prepare_data.py` qui produit un fichier `data.js` compact.
- **Visualisation** : D3.js v7, une page HTML statique par partie, sans serveur.
- **Justification** : D3 permet les vues liées, les transitions et les projections cartographiques nécessaires aux trois tâches. Séparer la préparation de l'affichage garde des pages légères et rapides.
- **Dépôt** : GitHub, avec un README qui décrit l'installation, l'architecture, la méthode et les limites.
