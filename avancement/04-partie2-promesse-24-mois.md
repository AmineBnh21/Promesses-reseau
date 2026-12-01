# 04 – Partie 2 : la promesse des 24 mois est-elle tenue ?

**Dates** : 17/11/2026
**Participants** : Amine

## Objectif
Répondre à la **tâche 1** : mesurer si les sites DCC sont mis en service dans les 24 mois, globalement et par opérateur.

## Réalisé
- Script `viz/partie2/prepare_data.py` : suivi de chaque `numero_site` d'un relevé trimestriel à l'autre. Le premier relevé où `sites_mes = 1` donne le trimestre de mise en service.
- Page [`viz/partie2/index.html`](../viz/partie2/index.html) : histogramme des délais avec repère des 24 mois, part à temps / en retard par opérateur, sites en attente hors délai, animation du déploiement trimestre par trimestre avec courbe synchronisée.

## Résultats
- 3 173 sites mis en service depuis 2022 T2 : **39 % en retard** de façon certaine, 27 % à temps, 34 % incertains.
- Délai médian : **24 mois**.
- **252 sites** ne sont toujours pas en service au-delà des 24 mois (jusqu'à 78 mois).
- Les opérateurs sont proches : de 37 % (Bouygues Telecom) à 41 % (SFR) de sites en retard.

## Décisions prises
- La date n'est connue qu'au trimestre près : classement en **à temps / incertain / en retard** plutôt qu'une date inventée.
- Les 1 284 sites déjà en service en 2022 T1 sont exclus du calcul des délais.

## Difficultés rencontrées
- Les reports de délai éventuellement accordés aux opérateurs ne sont pas publiés, donc pas pris en compte.

## Prochaines étapes
- [x] Décliner l'analyse par département (partie 3).
