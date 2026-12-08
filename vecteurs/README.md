# Du langage des signaux au langage des vecteurs de signaux

Notes de travail au format [markpage](https://markpage.org), une par version.
Chaque version commence par une section « Évolutions depuis la version
précédente ».

Une version reste ouverte, compléments et corrections compris, tant que la
suivante n'existe pas. On crée une nouvelle version quand on passe à une
nouvelle étape de l'étude. Dès qu'elle existe, la précédente est figée : on
ne la modifie plus, même pour une coquille.

| version | date | fichier | contenu |
| :--- | :--- | :--- | :--- |
| 0 | 8 décembre 2026 | `signaux-vecteurs-v0.md` | langage des signaux idéalisé, langage des vecteurs de signaux, uniformité des opérations, plongement et aplatissement, lois structurelles |
| 1 | 8 décembre 2026 | `signaux-vecteurs-v1.md` | réduction, chaîne des formes (normale scalaire, normale vectorielle, de calcul vectorielle), algorithme de vectorisation, régularisation par éléments neutres |
| 2 | 8 décembre 2026 | `signaux-vecteurs-v2.md` | la réindexation π explicitée : classification, factorisation, composition, exemples, routage de Faust (`route` = réindexation puis réduction, strictement plus général que la réindexation) |

Pour produire le PDF d'une version :

```sh
make vecteurs/signaux-vecteurs-v2.pdf
```
