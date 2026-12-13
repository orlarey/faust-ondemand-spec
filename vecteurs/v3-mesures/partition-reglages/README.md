# Largeur des classes selon la profondeur des signatures et la régularisation

Cette mesure répond au point ouvert 1 de `LES-CLASSES-VECTORIELLES.md`
(dépôt `orlarey/faust-migration`, commit aa4cc58). On y demande quelle
largeur de classes on perd en passant de d = 1 avec régularisation à
d = ∞ sans régularisation.

## Commandes

Le binaire porte `Source commit: 620230f22-modified`, c'est-à-dire le
contenu de `orlarey/faust-vectoriel` b77aa6d. La partition ne dépend pas
de l'émetteur.

```
L=$(cat tests/vectorize/corpus-examples.txt tests/vectorize/corpus-impulse.txt | sed "s|^|$PWD/|")
tests/vectorize/campaign.sh clsA "-vsig-d 1   -vsig-reg full,j,d -vsig-prim-ext" $L
tests/vectorize/campaign.sh clsB "-vsig-d inf -vsig-reg none     -vsig-prim-ext" $L
tests/vectorize/campaign.sh clsC "-vsig-d inf -vsig-reg full,j,d -vsig-prim-ext" $L
tests/vectorize/campaign.sh clsD "-vsig-d 1   -vsig-reg none     -vsig-prim-ext" $L
python3 synthese.py > synthese.tsv
```

Sur les 245 programmes du corpus, 244 sont vectorisés avec chacun des
quatre réglages. Le critère de correction tient pour tous. `dx7.dsp` est
refusé par le compilateur lui-même.

Les fichiers `mesures-X.tsv` ont une ligne par programme, avec les colonnes
de `-vsig-tsv`. Les largeurs y sont pondérées par les membres : les
colonnes `w1` à `w17p` comptent les nœuds, virtuels compris, rangés dans
les classes de chaque tranche de largeur.

## Résultats (`synthese.tsv`)

Parts des 139 409 nœuds du corpus, pondérées par les membres :

| réglage | classes | nœuds ajoutés | voies isolées | largeur ≥ 5 | ≥ 9 | ≥ 17 | programmes de mêmes nombre de classes et largeur moyenne que A |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A : d = 1, `full,j,d` (défaut des mesures) | 40 440 | 428 | 19,9 % | 66,7 % | 54,5 % | 36,5 % | 244 |
| B : d = ∞, `none` | 94 146 | 0 | 61,2 % | 27,2 % | 21,1 % | 16,9 % | 131 |
| C : d = ∞, `full,j,d` | 94 005 | 176 | 61,0 % | 27,3 % | 21,1 % | 17,1 % | 132 |
| D : d = 1, `none` | 40 591 | 0 | 20,1 % | 66,5 % | 54,2 % | 36,3 % | 183 |

La dernière colonne ne compare pas les partitions elles-mêmes. Elle compte
les programmes dont le nombre de classes et la largeur moyenne `wmean` sont
ceux du réglage A (`synthese.py`, ligne 14).

Lecture :

1. **La perte vient de la profondeur, pas de la régularisation.**
   - Passer de d = 1 à d = ∞ fait tomber la part des nœuds dans des
     classes d'au moins 9 voies de 54,5 % à 21,1 %. La part des voies
     isolées passe de 20 % à 61 %.
   - Retirer la régularisation, à d = 1, ne change presque rien (54,5 %
     contre 54,2 %).
2. **Avec d = ∞, la signature d'un nœud contient tout son sous-arbre,
   jusqu'aux entrées du programme.** Deux étages d'une cascade (un
   égaliseur, un analyseur par bandes, un phaser) ont des sous-arbres de
   profondeurs différentes et ne se ressemblent donc jamais. Les plus
   grandes pertes le montrent :
   - `spectral_level` passe d'une largeur moyenne de 31,7 à 1,05 ;
   - `parametric_eq`, de 17,6 à 1,1 ;
   - `cubic_distortion`, de 14,5 à 1,1.
3. **Avec d = 1, une voie a la forme « une tête et des trous ».** Ses
   opérandes sont des trous, rangés dans d'autres classes par congruence.
   C'est la définition de la proposition, où les entrées propres d'une
   voie sont des trous. Le réglage qui la respecte, sans nœud ajouté
   (invariant 3), est donc **D : d = 1 sans régularisation**, et non
   d = ∞.
4. **Le prix de D.** La part des rassemblements parfaits est de 72 %, la
   même qu'avec A ; elle est de 89 % à d = ∞. 1 241 rassemblements mêlent
   plusieurs tableaux. Ce sont les opérandes d'une classe qui viennent de
   classes différentes. En boucle, ils demandent une table d'indices ou
   une copie ; déroulés, ils ne coûtent rien de plus.

## La profondeur étage par étage, sans régularisation (`profondeur.tsv`)

Trois campagnes de plus, à d = 2, 3 et 4, avec `-vsig-reg none
-vsig-prim-ext` et le même binaire (fichiers `mesures-D2.tsv` à
`mesures-D4.tsv`). Pour chacune, 244 programmes sont vectorisés et le
critère tient. On cherche s'il vaut la peine d'affiner les classes de d = 1
en descendant progressivement en profondeur.

```
tests/vectorize/campaign.sh clsD<d> "-vsig-d <d> -vsig-reg none -vsig-prim-ext" $L    # d = 2, 3, 4
python3 profondeur.py > profondeur.tsv
```

| d | classes | voies isolées | largeur ≥ 5 | ≥ 9 | ≥ 17 | rassemblements | parfaits | mêlant plusieurs tableaux |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 40 591 | 20,1 % | 66,5 % | 54,2 % | 36,3 % | 63 693 | 72,3 % | 1 241 |
| 2 | 44 441 | 22,9 % | 63,6 % | 49,7 % | 32,6 % | 71 997 | 75,2 % | 983 |
| 3 | 46 774 | 24,6 % | 61,6 % | 48,2 % | 31,5 % | 76 391 | 76,5 % | 983 |
| 4 | 51 517 | 27,8 % | 58,0 % | 43,8 % | 28,5 % | 84 938 | 77,1 % | 1 051 |
| ∞ | 94 146 | 61,2 % | 27,2 % | 21,1 % | 16,9 % | 164 521 | 88,6 % | 1 650 |

Lecture :

1. **La largeur décroît par paliers réguliers jusqu'à d = 4, puis
   s'effondre.** Chaque étage retire de 1,5 à 4,5 points à la part des
   nœuds dans des classes d'au moins 9 voies. Entre d = 4 et d = ∞, cette
   part passe de 43,8 % à 21,1 %. Les cascades se séparent au-delà de
   quatre étages.
2. **Une profondeur uniforme échange mal la largeur contre la
   régularité.** De d = 1 à d = 4, on perd 10 points de nœuds dans les
   classes larges et l'on gagne 5 points de rassemblements parfaits. Le
   meilleur échange est le premier étage : de d = 1 à d = 2, on perd
   4,5 points de largeur et l'on gagne 2,9 points de régularité. Les
   rassemblements qui mêlent plusieurs tableaux passent de 1 241 à 983.
3. **Cela plaide pour un affinage adaptatif, classe par classe, plutôt que
   pour une profondeur uniforme.** Une profondeur uniforme coupe aussi les
   classes où la coupe ne rend rien de régulier. Un affinage adaptatif ne
   couperait que là où la coupe rend les rassemblements parfaits sans trop
   rétrécir les morceaux. Ces mesures ne disent pas quelle part de la
   largeur un tel affinage conserverait ; il faut l'implémenter pour le
   savoir.

Limite : la part de rassemblements parfaits est comptée par
rassemblement, et non par voie. Un rassemblement d'une classe d'une seule
voie est toujours parfait, ce qui gonfle la part à d = ∞, où les voies
isolées dominent.
