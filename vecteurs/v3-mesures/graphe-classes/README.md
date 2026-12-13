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
`Source commit: 9dc9bd841`. Les 25 graphes sont identiques, octet pour
octet, à ceux de la première version de la page (binaire au contenu de
6bce67a). Les 25 compilations et les 50 émissions C++ ont réussi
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

## Boucles de l'émetteur par tuiles

Le bouton « Boucles » superpose au graphe les boucles du code émis par
`-vsig-cpp`, pour le budget de fusion 0 (émetteur par défaut) ou 8 (coût
pondéré, 6bce67a). Les données viennent de `-vsig-cpp-loops`
(`orlarey/faust-vectoriel` 9dc9bd8).

Dans cet émetteur, un tableau par classe et par cadence est calculé à un
de ces endroits :

| endroit | `where` | boucle |
| :--- | :--- | :--- |
| hors des boucles d'échantillons (constantes, contrôles) | `slow` | aucune |
| sa propre boucle de tuile : voies à l'extérieur, échantillons en SIMD | `tile` | `T<a>` |
| une boucle sur les échantillons partagée par les tableaux d'un cycle | `sample` | `S<k>` |
| substitué là où il est lu (un seul lecteur, sans ligne, expression simple) | `subst` | celle du lecteur |
| substitué et recalculé à chaque lecture (budget > 0) | `recomp` | celles des lecteurs |

La raison d'un tableau stocké est la première qui s'applique :
`input` (entrée), `bysample`, `nofuse`, `line` (lu par un retard), `output`
(sortie), `unread`, puis `shared` (plusieurs lecteurs, ou une voie lue
deux fois), ou `notsimple` et `budget` quand le budget est positif.
Un tableau d'un cycle est toujours stocké, avec la raison `cycle`.

Sur la page :
- un halo teinté entoure chaque nœud de la couleur de sa boucle ;
- « couleur par boucle » échange les rôles : le remplissage prend la
  couleur de la boucle, et le contour celle de la classe ;
- une arête épaisse sort de sa boucle et passe par un tableau ; une
  arête fine reste dans la boucle ; un pointillé fin lit une valeur lente ;
- l'étiquette rouge, sous le premier membre d'un tableau stocké, donne la
  raison.

À d = 1, sans régularisation :

| exemple | b | tableaux | boucles T + S | substitués | stockés (raisons) | arêtes : tableau / boucle / lente |
| :--- | ---: | ---: | :--- | :--- | :--- | :--- |
| banc | 0 et 8 | 8 | 2 + 2 | 1 | 2 cycle, 1 sortie, 1 entrée | 8 / 3 / 7 |
| cascades | 0 et 8 | 7 | 1 + 4 | 0 | 4 cycle, 1 entrée | 6 / 0 / 6 |
| dbmeter | 0 et 8 | 29 | 2 + 1 | 9 | 3 cycle, 1 sortie, 1 entrée | 24 / 96 / 72 |
| DNN | 0 | 14 | 5 + 0 | 6 | 3 partage, 1 sortie, 1 entrée | 105 / 104 / 91 |
| DNN | 8 | 14 | 5 + 0 | 6 | 2 non simple, 1 budget, 1 sortie, 1 entrée | 105 / 104 / 91 |
| phaser | 0 | 226 | 16 + 3 | 27 | 69 cycle, 12 partage, 2 non simple, 1 sortie, 1 entrée | 148 / 344 / 374 |
| phaser | 8 | 226 | 8 + 3 | 27 + 8 recalculés | 69 cycle, 4 budget, 2 non simple, 1 sortie, 1 entrée | 82 / 410 / 374 |

Lecture :
- **cascades.** Chaque classe d'IIR est un cycle et a sa propre boucle
  sur les échantillons. Les quatre boucles se passent leurs valeurs par
  des tableaux : aucune arête ne reste dans une boucle. Un code scalaire
  calcule toute la cascade dans une seule boucle.
- **banc.** Les produits × sont substitués dans la boucle de la somme
  (`T0`). Les deux classes d'IIR (la bande 1 seule, les bandes 2 à 4) ont
  chacune leur boucle sur les échantillons.
- **phaser.** À b = 8, les huit tableaux partagés recalculés ramènent
  les boucles de 19 à 11, et les arêtes par tableau de 148 à 82. Les 69
  tableaux des deux groupes récursifs tiennent dans 3 boucles sur les
  échantillons.
- **DNN.** Le budget 8 ne recalcule rien : deux tableaux partagés sont
  des expressions non simples, et le troisième dépasse le budget.

### Corpus

Mêmes réglages, 178 programmes de `orlarey/faust-vectoriel` (96 de
`examples/`, 82 de `tests/`), ceux de la campagne de fusion ; la liste
est `corpus.txt` :

| budget | tableaux | lents | cycle | substitués | recalculés | partage | budget | entrée | sortie | non simple | ligne |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 29 939 | 15 404 | 6 473 | 5 640 | — | 1 634 | — | 219 | 206 | 187 | 176 |
| 8 | 29 939 | 15 404 | 6 473 | 5 640 | 1 154 | — | 411 | 219 | 206 | 256 | 176 |

Chaque tableau a au moins une boucle, et aucun substitué n'est lu dans
deux boucles à b = 0. Les comptes à b = 8 sont ceux du diagnostic de la
campagne de fusion (256 non simples, 206 sorties, 176 lignes, 219
entrées).

### Vérification de l'option

`-vsig-cpp-loops` ne fait qu'écrire un fichier. Sur les 178 programmes,
aux budgets 0 et 8, le C++ émis et les messages de `faust` sont
identiques, octet pour octet, à ceux d'un binaire compilé depuis 6bce67a
(712 fichiers comparés). La comparaison détecte un `+` remplacé par un
`-` dans un des fichiers. Aucun test de sémantique ni Gate 1 (réponses
impulsionnelles) n'a été lancé, puisque le code émis ne change pas.
Machine : VM Xeon 2,30 GHz AVX-512, 4 cœurs ; clang++ 18.1.3.

## Grandeurs RUM par boucle

Le modèle RUM est celui du backend scalaire `-lang ocpp -ls`
(`orlarey/faust-migration`, `RUM-SPEC.md` et `CSFUSE.md` ;
`compiler/generator/compile_scal.cpp`). `rum.py` en recode deux pièces et
les applique aux boucles de l'émetteur par tuiles :
- le glouton à trois régimes `modelSchedule`, avec ses scores, sa vivacité,
  sa pointe et overR ;
- le coût de l'oracle de fusion `blockCostShadow` :
  N_iter · (cycles + W_spill · overR) + C_L.

Le port a été fait à la lecture du code C++ ; il n'a pas été confronté au
C++ sur un même corps.

### Corps d'une boucle

Une itération du corps calcule :

| boucle | itération | corps | itérations par tuile de N échantillons |
| :--- | :--- | :--- | :--- |
| `T<a>` | une voie j de a, un vecteur de VL échantillons | un par voie | N / VL par corps |
| `S<k>` | un échantillon, toutes les voies du cycle | un seul, sans SIMD | N |

Dans un corps, comme dans `blockCostShadow` :

| ce qu'on lit | ce que le modèle en fait |
| :--- | :--- |
| valeur calculée dans le corps (le membre, un tableau substitué, un tableau du même cycle) | une op ; une somme ou un produit n-aire, n − 1 ops |
| constante, contrôle, tableau lent | une op sans dépendance, valeur vivante |
| tableau stocké hors du corps, lecture par une ligne à retard | un chargement, une place (W_load = 1) |
| entrée | rien |
| valeur relue pendant son propre calcul (récursion) | un chargement |
| fonction de la bibliothèque C, `%` sur des réels | un appel |

Un même nœud n'est calculé qu'une fois par corps : le compilateur C++
élimine les expressions répétées.

### Machine et budgets

Les mesures de temps ont été faites avec clang++ `-O3 -march=native` sur
un Xeon AVX-512 ; clang y préfère des vecteurs de 256 bits. D'où la
machine par défaut :

| paramètre | valeur | source |
| :--- | ---: | :--- |
| R | 24 | 32 registres ymm, gardés sous la capacité comme R = 20 sur M1 |
| U | 4 | RUM |
| M | 2 | 2 chargements par cycle |
| VL | 8 | flottants par vecteur de 256 bits |
| RCALLEE | 0 | x86-64 SysV : aucun registre vectoriel préservé |
| W_spill, C_L | 4, 20 | `-ls-spill`, `-ls-cl` |
| S, ops | 12, 1 024 | gardes de l'oracle de fusion |

Une boucle est « au-dessus du budget » si sa pointe dépasse R, ses flux
(tableaux lus et écrits, lignes) dépassent S, ou un corps dépasse 1 024
ops. Sur la page, son halo est cerclé de rouge, et le panneau donne ses
grandeurs : ops, chargements, valeurs lentes, appels, cycles, overR,
pointe, flux, coût. Pour une boucle de tuile, ce sont des moyennes par
corps.

### Le coût prédit-il les temps mesurés ?

C'est l'usage différentiel de RUM (`RUM-SPEC.md` §9.1) : l'accord de signe
sur les paires d'un même programme. Les paires sont les budgets 0 et 8 de
l'émetteur, mesurés dans `../chaines/fusion-temps-6bce67a.tsv` (VsigTDsp)
sur les 91 programmes dont le budget 8 change le code. Les exports de ces
programmes viennent de `exports-corpus.sh` (`faust-vectoriel` 9dc9bd8).
Résultats dans `rum-corpus.tsv` et `rum-corpus-synthese.txt`.

| seuil sur l'écart mesuré | accord | désaccord | sous le seuil |
| ---: | ---: | ---: | ---: |
| 0 | 43 | 48 | 0 |
| 2 % | 28 | 36 | 27 |
| 5 % | 14 | 14 | 63 |
| 10 % | 5 | 7 | 79 |

- **Autres machines.** Avec R = 16 ou 32, ou VL = 16, l'accord à 5 % est
  de 15 ou 16 sur 28. Le nombre de boucles, pris comme prédicteur,
  fait 13 sur 28.
- **Hasard.** Sous l'hypothèse du hasard, 28 paires donnent entre 9 et 19
  accords dans 95 % des cas.
- **Corrélation.** Celle des logarithmes des rapports, coût contre temps,
  est de 0,055.
- **Bruit.** Le code scalaire, inchangé, varie d'une série à l'autre de
  2,2 % en médiane et de 6,3 % au 9ᵉ décile. Seule une trentaine de paires
  est donc décidable.

Le coût RUM ne prédit donc pas le signe de l'écart entre les budgets 0 et
8 mieux que le hasard. C'est le même verdict que l'étape 0 de CSFUSE pour
le choix d'un ordonnanceur. Le modèle signale pourtant ce qu'il est fait
pour voir.
- **phaser.** À b = 8, des tableaux recalculés entrent dans la boucle du
  cycle `S40` (61 tableaux, 158 voies). La pointe passe de 29 à 52 pour
  R = 24, et le coût est multiplié par 13. Le temps mesuré augmente de
  6 % : le sens est juste, l'ampleur ne l'est pas.

## Coupe en deux

La barre « Coupe en deux » affiche la meilleure coupure du graphe par échantillon en deux boucles.
La méthode, sa vérification et les résultats sur le corpus sont dans `../coupures/README.md`.

- Bleu : la première boucle. Orange : la seconde. Gris : hors des boucles (constante, contrôle,
  entrée).
- Contour rouge : valeur écrite dans un tampon. Arête rouge : lecture de ce tampon par la seconde
  boucle.
- Trois choix : équilibre ≥ 0,25 ; équilibre ≥ 0,40 ; classes entières à équilibre ≥ 0,25.

À d = 1 sans régularisation :

| exemple | équilibre ≥ 0,25 : tampons | classes entières : tampons |
| :--- | ---: | ---: |
| banc | 3 | 3 |
| cascades | 0 (deux parties indépendantes) | 1 |
| dbmeter | 8 | 8 |
| DNN | 4 | 5 |
| phaser | 10 | 16 |

## Reproduire

```sh
ROOT=<faust-vectoriel> ./exports.sh        # exports/*.txt, measures.tsv, status.tsv
python3 graphe.py exports classes.html     # page autonome : page.html + données
ROOT=<faust-vectoriel> ./exports-corpus.sh <dossier>   # graphes et boucles du corpus
python3 rum-corpus.py <dossier> ../chaines/fusion-temps-6bce67a.tsv [R U M VL] \
    > rum-corpus.tsv 2> rum-corpus-synthese.txt
python3 rum.py <graphe.txt> <boucles.loops> [R U M VL]   # les boucles d'un programme
```

`exports.sh` lance, pour chaque exemple et chaque réglage :

```sh
faust -I $ROOT/libraries -I <dossier du .dsp> -vsig -vsig-d <d> -vsig-reg <reg> \
      -vsig-prim-ext -vsig-export exports/<ex>-<réglage>.txt \
      -vsig-tsv exports/measures.tsv <dsp> -o /dev/null
faust ... -vsig-prim-ext -vsig-cpp tmp.cpp -vsig-cpp-fuse-budget <0 | 8> \
      -vsig-cpp-loops exports/<ex>-<réglage>-b<budget>.loops <dsp> -o /dev/null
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
