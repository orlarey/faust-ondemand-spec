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

| réglage | classes | nœuds ajoutés | voies isolées | largeur ≥ 5 | ≥ 9 | ≥ 17 | programmes identiques à A |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A : d = 1, `full,j,d` (défaut des mesures) | 40 440 | 428 | 19,9 % | 66,7 % | 54,5 % | 36,5 % | 244 |
| B : d = ∞, `none` | 94 146 | 0 | 61,2 % | 27,2 % | 21,1 % | 16,9 % | 131 |
| C : d = ∞, `full,j,d` | 94 005 | 176 | 61,0 % | 27,3 % | 21,1 % | 17,1 % | 132 |
| D : d = 1, `none` | 40 591 | 0 | 20,1 % | 66,5 % | 54,2 % | 36,3 % | 183 |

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
