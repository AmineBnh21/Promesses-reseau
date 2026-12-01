# Pages du Wiki

Ce dossier contient la source des pages du [Wiki GitHub](https://github.com/AmineBnh21/Promesses-reseau/wiki). Le Wiki est un dépôt git séparé : on édite ici, puis on le recopie.

| Fichier | Page du Wiki |
|---|---|
| `Home.md` | Accueil |
| `Document-de-cadrage.md` | Document de cadrage (lien à mettre dans la feuille de suivi) |
| `_Sidebar.md` | Menu latéral |

## Publier

1. Une seule fois : sur GitHub, onglet **Wiki → Create the first page** → enregistrer (cela crée le dépôt du Wiki).
2. Ensuite, depuis la racine du projet :

```bash
git clone https://github.com/AmineBnh21/Promesses-reseau.wiki.git ../Promesses-reseau.wiki
cp wiki/Home.md wiki/Document-de-cadrage.md wiki/_Sidebar.md ../Promesses-reseau.wiki/
cd ../Promesses-reseau.wiki && git add . && git commit -m "Mise à jour du wiki" && git push
```
