# Taux de compression des classes

La vectorisation par classes comprime la forme normale scalaire : une
classe de w membres décrit w opérations par un seul corps et par des
rassemblements. Cette mesure définit une longueur de description de
chaque forme, calcule leur rapport C sur le corpus pour plusieurs
profondeurs de signature, puis compare C à la taille du code compute()
effectivement compilé.

## Définition

Les deux longueurs sont calculées par `-vsig-tsv`, colonnes `lscal`,
`lvec` et `compress` (`orlarey/faust-vectoriel` fd4beea).

- **L_scal** compte les opérations de la forme normale scalaire S_N :
  - les nœuds réels (sans les nœuds ajoutés par la régularisation) ;
  - leurs arcs (sans les termes 0·v de (Reg_0)) ;
  - les sorties ;
  - les définitions des groupes récursifs.
- **L_vec** compte la description de la forme normale vectorielle :
  - un corps par classe non vide ;
  - pour chaque rassemblement, le nombre de ses **morceaux**. Un morceau
    est une suite maximale de voies qui lisent une seule classe à une
    position affine a·j + b. Un rassemblement parfait, une tranche, un pas
    constant ou une diffusion coûtent donc 1. Un rassemblement qui exige
    une table d'indices complète coûte sa largeur w, ce qui est la borne
    supérieure ;
  - pour une réduction non zippée, le nombre de suites de membres de même
    arité (le découpage κ).
- Les constantes propres à chaque voie ne sont pas comptées : ce sont des
  données, et non du code.
- **C = L_scal / L_vec.** Quand toutes les classes sont des singletons,
  chaque corps décrit un nœud et chaque rassemblement de largeur 1 un
  arc, donc C = 1. Il y a une exception : un rassemblement qui lit deux
  fois le même nœud est une diffusion et ne coûte qu'un morceau. À d = 1,
  93 programmes n'ont que des singletons. Pour 81 d'entre eux,
  L_vec = L_scal. Pour les 12 autres, L_vec = L_scal − 1 : ils envoient
  le même signal sur deux sorties (`<: _, _`).

## Commandes

Le binaire porte `Source commit: b77aa6dc6-modified`, c'est-à-dire le
contenu de `orlarey/faust-vectoriel` fd4beea. Les campagnes sont lancées
depuis la racine de ce dépôt :

```
L=$(cat tests/vectorize/corpus-examples.txt tests/vectorize/corpus-impulse.txt | sed "s|^|$PWD/|")
tests/vectorize/campaign.sh clsMA   "-vsig-d 1   -vsig-reg full,j,d -vsig-prim-ext" $L
tests/vectorize/campaign.sh clsM<d> "-vsig-d <d> -vsig-reg none     -vsig-prim-ext" $L   # d = 1, 2, 3, 4, inf
python3 compression.py > compression.tsv
```

Les fichiers `mesures-A.tsv` et `mesures-d<d>.tsv` sont les
`measures.tsv` de ces campagnes. Pour chaque réglage, 244 des 245
programmes sont vectorisés et le critère de correction tient pour tous ;
`dx7.dsp` est refusé par le compilateur lui-même.

Ces campagnes reprennent les réglages de `../partition-reglages/` (A, D,
D2, D3, D4, B). Toutes les colonnes communes, sauf le temps `us`, y sont
identiques sur les 244 programmes. La comparaison signale bien une
différence quand on modifie à la main un nombre de classes. Les nouvelles
colonnes ne changent donc pas la partition.

## C sur le corpus (`compression.tsv`)

| réglage | L_vec | corps | routage | C global | C médian | C = 1 | C ≥ 2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A : d = 1, `full,j,d` | 149 312 | 40 440 | 108 872 | 2,66 | 1,26 | 81 | 76 |
| d = 1, `none` | 149 406 | 40 591 | 108 815 | 2,66 | 1,26 | 81 | 76 |
| d = 2 | 151 104 | 44 441 | 106 663 | 2,63 | 1,22 | 84 | 75 |
| d = 3 | 156 680 | 46 774 | 109 906 | 2,54 | 1,13 | 88 | 74 |
| d = 4 | 168 133 | 51 517 | 116 616 | 2,36 | 1,12 | 91 | 72 |
| d = ∞ | 281 042 | 94 146 | 186 896 | 1,41 | 1,04 | 94 | 45 |
| meilleure profondeur par programme | 143 721 | | | 2,77 | | | |

Notes sur le tableau :

- L_scal vaut 397 364 pour tous les réglages.
- Le routage compte les morceaux des rassemblements et ceux de κ.
- Le C global est le rapport des sommes sur le corpus ; le C médian est
  la médiane des C par programme.
- Les colonnes C = 1 et C ≥ 2 comptent des programmes, sur 244.

Lecture :

1. **La compression est concentrée sur une minorité de programmes.** À
   d = 1, le C global est de 2,66, mais la médiane n'est que de 1,26 :
   - un tiers des programmes (81) ne se comprime pas du tout ;
   - un autre tiers (76) se comprime au moins de moitié (C ≥ 2) ;
   - le maximum, 34,9, est `matrix.dsp`.
2. **C confirme le choix de d = 1 sans régularisation.**
   - Retirer la régularisation ne coûte presque rien : 2,661 contre
     2,660.
   - C décroît ensuite avec la profondeur. Chaque étage ajoute des corps,
     et le routage qu'il rend plus régulier ne compense pas : à d = ∞, le
     routage lui-même augmente, car les voies isolées multiplient les
     rassemblements.
3. **Une profondeur choisie par programme ne gagne que 4 %.**
   - Choisir pour chaque programme la profondeur de plus petit L_vec
     donne C = 2,77, contre 2,66.
   - d = 1 est déjà le meilleur choix pour 212 programmes sur 244 ; d = 2
     l'est pour 23.
   - Les gains se concentrent sur quelques réseaux de mélange :
     `fdnRev` (L_vec de 6 460 à 4 975 à d = ∞), `nfc_decoder` (1 696 à
     986 à d = 4) et `spcap` (414 à 184 à d = 2).
   - C'est un argument pour que l'affinage adaptatif, classe par classe,
     prenne L_vec comme critère d'arrêt : il ne coupe une classe que si
     L_vec diminue.

## C et la taille du code (`tailles.tsv`, `tailles-synthese.txt`)

On compile, pour chaque programme et chaque profondeur, deux codes :

- le code scalaire (`faust -scal`) ;
- le code de la forme normale vectorielle, émis par tuiles (`-vsig-cpp`,
  mode par défaut), en `float`.

Le compilateur est `clang++` 18.1.3, avec `-O3 -march=x86-64-v3`. On mesure
S, la taille en octets des fonctions dont le nom contient `compute`
(`nm -S`). La taille ne dépend pas de la machine.

```
ROOT=<faust-vectoriel> ./taille-corpus.sh <liste des 244 programmes, chemins absolus> <dossier>
python3 tailles.py <dossier>/tailles.tsv > tailles-synthese.txt
```

Sur les 244 programmes, 178 sont émis à toutes les profondeurs. L'émetteur
refuse les 66 autres, qui contiennent une table (`rdtable`, `waveform`),
une enveloppe `bpf`, une fonction externe, une variable externe ou un
fichier son.

Taille de compute(), sommée sur les 178 programmes émis :

| d | S_scal | S_vec | S_scal / S_vec | L_scal / L_vec | S_vec < S_scal | boucles |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 312 938 | 3 347 285 | 0,39 | 2,66 | 9 | 9 387 |
| 2 | 1 312 938 | 3 149 999 | 0,42 | 2,71 | 10 | 9 729 |
| 3 | 1 312 938 | 3 193 247 | 0,41 | 2,66 | 10 | 10 198 |
| 4 | 1 312 938 | 3 402 458 | 0,39 | 2,55 | 10 | 10 892 |
| ∞ | 1 312 938 | 3 863 193 | 0,34 | 1,45 | 9 | 17 951 |

À d = 1, rapport S_scal / S_vec par tranche de C :

| C | programmes | médiane | maximum | S_vec < S_scal |
| :--- | ---: | ---: | ---: | ---: |
| C = 1 | 55 | 0,26 | 0,84 | 0 |
| 1 < C < 1,5 | 47 | 0,27 | 0,80 | 0 |
| 1,5 ≤ C < 2,5 | 27 | 0,30 | 1,22 | 2 |
| 2,5 ≤ C < 4 | 19 | 0,41 | 1,39 | 1 |
| 4 ≤ C < 8 | 25 | 0,46 | 2,19 | 3 |
| C ≥ 8 | 5 | 1,44 | 1,97 | 3 |

Lecture :

1. **L_vec prédit la taille absolue du code vectoriel.**
   - Sur les programmes, à d = 1, la corrélation de rang entre L_vec et
     S_vec est de 0,84. Elle est de 0,90 entre L_scal et S_scal.
   - Un ajustement S_vec ≈ 24 · L_vec explique 80 % de la variance. Avec
     le nombre de boucles en plus, S_vec ≈ 15 · L_vec + 147 · boucles, il
     en explique 91 %.
   - Le code scalaire coûte 3,8 octets par unité de L_scal.
2. **Agrégé sur le corpus, C classe les profondeurs comme la taille.**
   Sur les 178 programmes émis, d = 2 a à la fois le plus grand C (2,71)
   et le plus petit code (3,15 Mo). Viennent ensuite d = 3 et d = 1, à
   égalité en C (2,657 et 2,656) et proches en taille, puis d = 4, puis
   d = ∞, dans le même ordre pour les deux mesures.
3. **C ne prédit pas, programme par programme, si le code vectoriel est
   plus petit que le code scalaire.**
   - La corrélation de rang entre C et S_scal / S_vec n'est que de 0,27.
   - Entre deux profondeurs d'un même programme, l'ordre de L_vec et celui
     de S_vec coïncident dans 369 paires sur 569 (65 %).
   - La médiane du rapport croît avec C, mais le code vectoriel n'est plus
     petit que pour 9 programmes. Au total, il est 2,5 fois plus gros.
4. **La cause est le coût fixe de l'émetteur par tuiles, et non la
   partition.**
   - Une unité de L_vec coûte 24 octets, une unité de L_scal 3,8, soit un
     facteur 6,4.
   - Même à C = 1, où les deux descriptions ont la même longueur, compute()
     est près de 4 fois plus gros (médiane 0,26). Exemple : `APF`
     (C = 1, 3 boucles) compte 413 instructions contre 94 en scalaire,
     dont 47 sur des registres `ymm`. `clang` vectorise les boucles sur
     les tuiles et leur ajoute des restes ; les signaux passent par des
     tableaux de tuile.
   - Le seuil de rentabilité de l'émetteur actuel est donc élevé. La
     médiane du rapport ne dépasse 1 qu'au-delà de C = 8 (cinq
     programmes). Les 9 programmes plus petits sont en partie des
     doublons entre les exemples et les tests d'impulsion :
     - `matrix` (C = 34,9 ; rapport 1,97, deux fois) ;
     - `bells` (8,2 ; 1,44) ;
     - `spat` (5,0 ; 1,02) ;
     - `midiTester` (4,8 ; 2,09) ;
     - `spcap` (4,5 ; 2,19) ;
     - `midi_tester` (3,3 ; 1,39) ;
     - `quadEcho` et `quadecho` (1,7 et 1,8 ; 1,22).
   - Cela rejoint l'invariant 4 de la proposition (tout déroulé redonne
     le code d'aujourd'hui) : ce qui ne se comprime pas doit être
     déroulé. C dit où une boucle peut être rentable. Le facteur de 6,4 dit ce qu'il
     faut gagner sur le coût d'une boucle pour abaisser ce seuil.

## Limites

- C mesure une longueur de description, et non un temps. La taille du code
  compte pour le cache d'opérations de Zen 5, mais deux codes de même
  taille peuvent différer beaucoup en temps (voir `../classes-kirchhoff/`).
- Les tailles portent sur le seul émetteur par tuiles. Le mode mixte et un
  émetteur qui déroulerait les classes étroites donneraient d'autres
  facteurs.
- Le coût d'un rassemblement par morceaux affines est un choix. Une table
  d'indices complète coûte w, quelle que soit la longueur de ses suites
  régulières. Une partition qui suit de près la structure d'un programme
  peut donc être pénalisée par rapport à un émetteur capable de lire des
  tables compressées.
- Dans la sortie brute de la mesure des tailles, 12 lignes sur 1 220
  commençaient par quatre espaces ; tous leurs champs étaient intacts.
  Ces espaces ont été retirés, et la colonne des boucles a été lue dans
  les sorties de `vsig-cpp` conservées par la mesure. La version publiée
  de `taille1.sh` produit directement cette colonne et redirige la sortie
  standard du compilateur Faust. Elle a été vérifiée sur deux programmes
  (`APF`, `oneSourceToStereo`), où elle donne les mêmes tailles.
