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
| 2 | 8 décembre 2026 | `signaux-vecteurs-v2.md` | la réindexation π explicitée : classification, factorisation, composition, exemples, routage de Faust (`route` = réindexation puis réduction, strictement plus général que la réindexation), diagrammes commutatifs des traductions entre scalaire et vectoriel |
| 3 | 9 décembre 2026 | `signaux-vecteurs-v3.md` | consolidation expérimentale : correspondance entre constructeurs réels et langage idéalisé (clé d'un nœud), prototype branché sur la forme normale, mesures, hypothèses à tester, corpus et plan d'expérience |
| 3, complément | 10 et 12 décembre 2026 | `generation-code-v3.md` | génération de code C++ depuis la forme normale vectorielle, vérification, comparaison des temps avec `-scal` et `-vec` sur des bancs et sur le corpus, hypothèse $(H_{10})$ ; mode mixte et hypothèse $(H_{10}')$ |

Les versions 0 à 2 posent le modèle et l'algorithme sur un noyau sans
horloges. La version 3 les confronte au compilateur réel sur ce même noyau.
L'extension du langage (on-demand, horloges, éléments d'interface, tables)
est prévue pour la version 4.

Les mesures de la version 3 sont dans `v3-mesures/`, celles du complément
sur la génération de code dans `v3-mesures/codegen/`. L'expérience à la main des classes vectorielles (proposition `LES-CLASSES-VECTORIELLES.md`) sur `2dKirchhoffThinPlate` est dans `v3-mesures/classes-kirchhoff/`, la largeur des classes selon la profondeur des signatures et la régularisation dans `v3-mesures/partition-reglages/`, et le taux de compression C = L_scal / L_vec des classes, comparé à la taille du code compute(), dans `v3-mesures/compression/`, et le potentiel des chaînes de classes (supercombinateurs) dans `v3-mesures/chaines/`.

Hors versions, `markpage-diagrammes-categories.md` rassemble les anomalies et
les suggestions d'évolution de markpage relevées en écrivant les diagrammes
de catégories de la version 2.

Pour produire le PDF d'une version :

```sh
make vecteurs/signaux-vecteurs-v3.pdf
```
