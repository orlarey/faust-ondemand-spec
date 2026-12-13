# Graphe des signaux coloré par classe vectorielle

Une page interactive dessine le graphe de la forme normale vectorielle
(nœuds de V_N, arêtes enfant → parent, de gauche à droite). Chaque nœud
est coloré selon sa classe : les nœuds de même couleur sont les voies d'un
même calcul vectoriel. Le dessin est le même pour tous les réglages d'un
exemple ; seules les couleurs changent.

Page publiée : <https://claude.ai/artifact/7xYFPffTuLLJmkBThwXLgW>.

## Lecture

| Marque | Sens |
| :--- | :--- |
| couleur partagée | classe de largeur ≥ 2 ; la teinte dépend du plus petit nœud de la classe, donc une classe inchangée garde sa couleur d'un réglage à l'autre |
| gris | classe à un seul membre |
| arête rouge pointillée | position d'argument mélangée : les membres d'une classe d'opérateur à arité fixe y lisent des enfants de classes différentes |
| arc pointillé | récursion, de la définition `g i` d'un groupe vers sa projection `Xg.i` |
| contour pointillé | nœud virtuel ajouté par la régularisation (`lifted = 1`) |
| trait rouge à droite | sortie du programme |

Survoler ou toucher un nœud isole sa classe et les nœuds qu'elle lit ;
le panneau donne les membres et, position par position, ce que lisent les
voies et les classes correspondantes. Les opérandes d'un `+` ou d'un `×`
associatif-commutatif forment une collection : ils sont listés sans
position et ne sont jamais marqués « mélangés ».

## Exemples et réglages

Exemples : `exemples/banc.dsp`, `exemples/cascades.dsp`, et dans
`orlarey/faust-vectoriel` `examples/analysis/dbmeter.dsp`,
`examples/filtering/DNN.dsp`, `examples/phasing/phaser.dsp`.

Réglages : `-vsig-d 0, 1, 2, inf` avec `-vsig-reg none`, et `-vsig-d 1`
avec `-vsig-reg full,j,d`.

Exports du 13 décembre 2026, `exports/compiler.txt` :
`Source commit: d12eeed37-modified`. Le binaire a été compilé depuis
l'arbre de travail au contenu de 6bce67a ; `-vsig-export` et `-vsig-tsv`
n'ont pas changé depuis d12eeed. Les 25 compilations ont réussi
(`exports/status.tsv`).

| exemple | nœuds | classes d=0 | d=1 | d=1 rég. | d=2 | d=∞ |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| banc | 16 | 8 | 8 | 6 | 8 | 8 |
| cascades | 10 | 5 | 7 | 7 | 10 | 10 |
| dbmeter | 135 | 30 | 30 | 30 | 30 | 30 |
| DNN | 217 | 14 | 14 | 14 | 20 | 22 |
| phaser | 506 | 167 | 192 | 193 | 200 | 373 |

Avec la régularisation, banc a 18 nœuds, DNN 219 et phaser 510. Les
nœuds virtuels s'ajoutent à la fin, les identifiants des autres nœuds ne
changent pas, et seul le consommateur de chaque nœud virtuel est
réorienté vers lui : un nœud dans banc, DNN et phaser. Sans
régularisation, les exports d'un même exemple sont identiques d'un
réglage à l'autre, à la colonne `class` près. Ces deux propriétés ont
été vérifiées sur les 25 exports.

## Ce que montrent les deux petits exemples

**banc** (`process = _ <: par(i, 4, fi.pole(0.9 - 0.1*i) * (i+1)) :> _;`).
- Les opérandes de la somme forment une collection, donc les trois
  produits `×` sont regroupés.
- Par congruence, leurs opérandes le sont aussi : les IIR des bandes 2 à 4
  et les gains 2, 3, 4.
- La bande 1 a le gain 1 et donc pas de produit : son IIR reste seul.
- La régularisation insère le produit virtuel `1 × IIR`, et les quatre IIR
  se rejoignent (8 → 6 classes, C de 1,94 à 2,69).
- La profondeur d n'a pas d'effet sur cet exemple : `×` et `IIR` diffèrent
  déjà par leur tête.

**cascades** (`process = _ <: par(i, 3, seq(j, i+1, fi.pole(0.5 + 0.1*i)));`).
Les trois sorties forment la collection de départ.

| d | ce qui se passe | classes |
| :--- | :--- | ---: |
| 0 | Les trois sorties sont regroupées. La position 0 est mélangée : `in0` pour la première sortie, un IIR pour les deux autres. | 5 |
| 1 | La signature voit la tête des enfants. `IIR(in, c)` se sépare de `IIR(IIR, c)`, donc seules les deux cascades longues restent regroupées, avec leurs avant-derniers étages. | 7 |
| 2 | Les signatures des trois sorties diffèrent toutes : plus aucune graine, toutes les classes sont des singletons. | 10 |

C = L_scal / L_vec vaut 25/14 = 1,79 à d=0, 25/18 = 1,39 à d=1 et
25/25 = 1 à d=2.

**Positions mélangées.** Le tableau compte, sur les données, les
couples (classe d'opérateur à arité fixe, position) dont les enfants
sont dans plusieurs classes.

| exemple | d=0 | d=1 | d=1 rég. | d=2 | d=∞ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| cascades | 2 classes, 2 positions | 1, 1 | 1, 1 | 0 | 0 |
| phaser | 2 classes, 4 positions | 1, 1 | 1, 1 | 0 | 0 |

Ces positions donnent, dans le dessin de phaser sans constantes, 23 puis
16 arêtes rouges. banc, dbmeter et DNN n'en ont aucune, à aucun
réglage : chaque position d'opérateur y lit une seule classe. Leurs
rassemblements portent sur l'ordre des voies, ou sur des opérandes de `+`
et de `×`, qui forment des collections et ne sont pas marqués.

## Reproduire

```sh
ROOT=<faust-vectoriel> ./exports.sh        # exports/*.txt, measures.tsv, status.tsv
python3 graphe.py exports classes.html     # page autonome : page.html + données
```

`exports.sh` lance, pour chaque exemple et chaque réglage :

```sh
faust -I $ROOT/libraries -I <dossier du .dsp> -vsig -vsig-d <d> -vsig-reg <reg> \
      -vsig-prim-ext -vsig-export exports/<ex>-<réglage>.txt \
      -vsig-tsv exports/measures.tsv <dsp> -o /dev/null
```

Le format de `-vsig-export` est décrit dans l'en-tête de `graphe.py`.

### Mise en page

`graphe.py` place les nœuds en couches, de gauche à droite.
- Un opérateur est placé à sa hauteur + 1.
- Une entrée est placée en couche 0.
- Une feuille (constante, contrôle, projection) est placée une couche
  avant son premier consommateur.
- Une arête qui saute des couches reçoit un nœud de passage par couche
  traversée (Sugiyama), si leur total reste ≤ 2 × nœuds. Au-delà, seules
  les arêtes issues d'opérateurs en reçoivent, puis aucune. Phaser est
  dans ce dernier cas.
- Seize balayages barycentriques fixent l'ordre vertical.
- La mise en page est calculée une fois par exemple, sur l'export qui a
  le plus de nœuds.

`page.html` est le gabarit ; la page publiée est `classes.html`, qui
n'est pas versionnée car elle est produite.
