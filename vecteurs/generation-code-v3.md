---
title: Du langage des signaux au langage des vecteurs de signaux
subtitle: Génération de code depuis la forme normale vectorielle — complément de la version 3, 10 et 12 décembre 2026
date: 12 décembre 2026
document-style: note-a4
language: fr
---

# La question

La version 3 a établi que la vectorisation retrouve, dans les programmes
Faust réels, les vecteurs de signaux qui font le même calcul. Elle ne dit
pas si ces vecteurs servent à quelque chose. Ce complément pose la question
suivante : **le code C++ produit à partir de $V_{\mathrm{N}}$ est-il plus
rapide que celui des modes existants de Faust ?**

On écrit pour cela un générateur de code minimal depuis $V_{\mathrm{N}}$ :
un tableau par vecteur, une boucle par opération. On compare ensuite le code
produit à celui de `faust -scal` et de `faust -vec`, sur des bancs
paramétriques puis sur le corpus de la version 3.

L'hypothèse à réfuter, numérotée à la suite de celles de la version 3, est
la suivante.

| hypothèse | énoncé | mesure | réfutée si |
| :--- | :--- | :--- | :--- |
| $(H_{10})$ gain | le gain du code de $V_{\mathrm{N}}$ sur le code scalaire croît avec la largeur moyenne des vecteurs et la part des rassemblements parfaits ; il est négatif sous un seuil de largeur | temps par échantillon des codes comparés, largeur moyenne, part des opérandes lus directement | le gain ne dépend pas de la largeur, ou il est positif à toute largeur, ou négatif à toute largeur |

# Le générateur

## Principe

L'option `-vsig-cpp <fichier>` du prototype (dépôt `orlarey/faust-vectoriel`,
branche `ccr-2142cacb-x7mc69`) écrit une classe C++ qui calcule
$V_{\mathrm{N}}$. Elle n'est écrite que si le critère de correction est vrai
et si chaque nœud peut être émis ; sinon le compilateur donne la raison du
refus. La classe a l'interface d'un `dsp` de Faust (`init`, `compute`,
`buildUserInterface`), ce qui permet de la comparer aux classes produites par
le compilateur.

Le générateur fait le moins de choix possible : chaque vecteur de
$V_{\mathrm{N}}$ devient **un tableau**, chaque opération **une boucle** sur
les voies de ce tableau. Un vecteur est une classe, coupée au besoin :

- **par cadence** : les constantes sont calculées dans `instanceConstants`,
  les valeurs de l'interface une fois par bloc, le reste à chaque
  échantillon ;
- **par profondeur d'évaluation**, quand une classe contient deux nœuds dont
  l'un dépend de l'autre au même instant (une chaîne). Dans le corpus,
  24 programmes émis sur 178 ont de 2 à 25 classes coupées ainsi.

Les opérandes d'une opération sont lus par la réindexation π de la version 2 :

- directement (`s5[j]`), quand le rassemblement est parfait ;
- par un indice arithmétique : une constante, `j + b`, ou la forme
  `b + a (j mod P) + c ⌊j / P⌋`, qui couvre les pas et les répétitions des
  matrices ;
- sinon par une table d'indices, constante de la classe ;
- par une copie, run par run, quand le rassemblement mêle plusieurs tableaux.

Un rassemblement de constantes ou de valeurs de bloc, lu à chaque échantillon,
est fait une fois pour toutes, à la cadence de ses sources. Les retards sont
des lignes à retard par tableau, des tampons circulaires de longueur
$2^k$ ; un retard variable est borné à l'exécution par la longueur de sa
ligne. Une réduction $κ$ dont toutes les voies ont le même nombre
d'opérandes est une seule boucle ; sinon elle est écrite voie par voie.

L'arithmétique est celle du code scalaire de ce compilateur, pour que les
résultats soient comparables : entiers modulo $2^{32}$, décalages modulo 32,
`fmod` avec le même raccourci, versions en ligne de `sin`, `cos` et `tanh`
en simple précision, puissances entières écrites comme des produits.

## Deux manières de parcourir le temps

Le premier générateur calculait tous les tableaux échantillon par
échantillon. Il est rapide quand les vecteurs sont étroits et récursifs, mais
il perd ce que le compilateur C++ sait faire seul. Une boucle scalaire sans
récursion, `faust -scal`, est vectorisée **selon le temps** par `clang` : sur
un produit par une matrice 4 × 4, le code scalaire coûte 0,9 ns par
échantillon, quatre fois moins que le premier générateur.

D'où un second parcours, **par tuiles** d'échantillons :

- les tableaux sont groupés en boucles, une par composante fortement connexe
  du graphe des tableaux, retards compris ;
- un tableau qui n'est dans aucun cycle a sa propre boucle, sur toute la
  tuile. Il est rangé échantillon après échantillon (`[w][tuile]`), et le
  compilateur C++ le vectorise selon le temps ;
- les tableaux d'un cycle sont calculés ensemble, échantillon par
  échantillon, rangés voie après voie (`[tuile][w]`). Ils sont vectorisés
  selon les voies, ce que seul $V_{\mathrm{N}}$ permet ;
- un retard d'au moins une tuile ne lit que les tuiles précédentes : il ne
  crée ni ordre ni cycle. La taille de la tuile (au plus 64 échantillons, au
  plus $2^{14}$ valeurs par tuile) est choisie pour laisser le moins de voies
  possible dans des cycles. C'est ce qui permet de calculer un réseau de
  retards bouclé comme un calcul sans récursion ;
- un tableau lu à un seul endroit, sans ligne à retard, est fusionné dans son
  lecteur, comme le code scalaire fusionne ses expressions ;
- une réduction dont les opérandes sont lus dans un même tableau est une
  boucle sur ses opérandes, dans leur ordre, par blocs de 16 échantillons
  dont les sommes restent dans les registres.

Les deux parcours sont gardés et mesurés tous les deux : `-vsig-cpp-tile 1`
donne le parcours par échantillons, la valeur par défaut le parcours par
tuiles. Les mesures montrent qu'aucun des deux ne domine l'autre (section
« Bancs paramétriques »).

## Couverture

Dans la version 3, le mélange `mix`, le filtre `IRM`, `tpt` et les bargraphes
sont des feuilles opaques de $S_{\mathrm{N}}$ : leurs branches n'y entrent
pas. Il faut donc les rendre primitifs pour les émettre. C'est ce que fait
l'option `-vsig-prim-ext`. Sans elle, les mesures des campagnes de la
version 3 sont inchangées : refaites avec le binaire de ce complément
(`Source commit: 73118360f`), les campagnes `c7c` et `c8b` donnent les
mêmes mesures, programme par programme, temps exceptés, et le même code
produit. Les mesures de ce complément sont faites avec
l'option.

Sur les 245 programmes du corpus réel, le générateur émet 178 programmes avec
`-vsig-prim-ext` et 82 sans. Les 67 refus restants sont les suivants :

| raison | programmes |
| :--- | ---: |
| tables (`rdtable`, `rwtable`, y compris celles des oscillateurs de la bibliothèque) | 53 |
| formes d'onde (`waveform`) | 6 |
| fonctions externes (`ffunction`) | 2 |
| fichiers son (`soundfile`) | 2 |
| fonctions affines par morceaux (`bpf`) | 2 |
| variable externe (`fvariable`) | 1 |
| refusé par le compilateur lui-même (`dx7.dsp`) | 1 |

Les tables sont le seul manque important : elles relèvent de la version 4,
avec les éléments d'interface et les horloges.

# Vérification

## Méthode

Le banc `tests/vectorize/codegen/bench.cpp` compile cinq classes d'un même
programme dans un même exécutable :

| classe | production |
| :--- | :--- |
| `ScalDsp` | `faust -scal` |
| `RingDsp` | `faust -scal -mcd 0` : tous les retards en tampons circulaires |
| `VecDsp` | `faust -vec` |
| `VsigDsp` | `faust -vsig … -vsig-cpp-tile 1` : $V_{\mathrm{N}}$ échantillon par échantillon |
| `VsigTDsp` | `faust -vsig … -vsig-cpp` : $V_{\mathrm{N}}$ par tuiles |

La vérification compile en double précision, avec `-ffp-contract=off`. Elle
calcule 48 000 échantillons par blocs de 256, sur la même entrée pour chaque
classe : un bruit blanc d'amplitude 0,5 sur la première moitié, puis du
silence. Les boutons et les cases à cocher sont tenus à 1 pendant le premier
quart, pour que les programmes déclenchés produisent un son. Pour chaque
classe, elle donne le plus grand écart à `ScalDsp`, relatif à la crête de
chaque sortie. Les valeurs non finies doivent être identiques.

## Résultats

Commande : `tests/vectorize/codegen/run-codegen.sh check <liste>` avec les
options `-vsig-reg full,j,d -vsig-prim-ext`, binaire
`Source commit: 73118360f`, `clang++` 18.1.3, sur les 245 programmes du
corpus.

- Les 178 programmes émis sont justes dans les deux parcours : le plus grand
  écart relatif est $1{,}3 · 10^{-11}$ (`violin.dsp`, dont les filtres
  récursifs amplifient les différences d'arrondi). Il est d'au plus
  $10^{-12}$ partout ailleurs. Les classes `RingDsp` et `VecDsp` ont un écart
  nul.
- Un programme (`statespace.dsp`) produit des valeurs non finies, les mêmes
  dans les cinq classes.
- 68 programmes ont des boutons ou des cases à cocher. Cinq ont une sortie
  identiquement nulle (`constant`, `dbmeter` deux fois, `midi_tester`,
  `noiseMetadata`) : pour eux, la vérification ne dit rien.
- Pour un programme (`prefix.dsp`), le code de `faust -vec` ne compile pas.
  `ScalDsp` remplace alors `VecDsp`.

La vérification a été mise en défaut avant d'être crue, en modifiant à la
main un fichier produit :

- dans `karplus.dsp`, un coefficient multiplié par 1,0001 donne un écart de
  $1{,}6 · 10^{-3}$ ;
- un retard décalé d'un échantillon donne 0,76, et 2,0 dans le parcours par
  tuiles (`biquad-4`) ;
- une altération sur une voie dont la valeur est nulle (atténuation 0) ne se
  voit pas, comme attendu.

# Protocole de mesure

**Machine.** Intel Xeon à 2,30 GHz (AVX-512), 4 cœurs, une machine
virtuelle. `clang++` 18.1.3, options `-O3 -march=native`, simple
précision, `-std=c++17`. Les dénormaux sont mis à zéro (FTZ et DAZ) pour
toutes les classes.

**Mesure.** Le temps par échantillon est mesuré sur 65 536 échantillons, par
blocs de 256, avec 7 tours entrelacés des cinq classes : on garde le meilleur
tour de chaque classe. L'exécutable est lancé trois fois, attaché au cœur 2
(`taskset`), et l'on garde le meilleur des trois. Le bruit d'une exécution à
l'autre est de l'ordre de ±20 % sur cette machine. Un écart de moins de 25 %
entre deux classes n'est donc pas significatif.

**Ce que l'on compare.** Le gain d'un code de $V_{\mathrm{N}}$ est le
rapport des temps $t_{\text{réf}} / t_{V}$. Il est supérieur à 1 quand
$V_{\mathrm{N}}$ est plus rapide. On le donne contre trois références :

- `-scal`, le mode par défaut de Faust ;
- `-scal -mcd 0`, qui isole l'effet des tampons circulaires. `-scal` copie
  ses petits retards d'une case à l'autre à chaque échantillon, ce qui
  allonge la chaîne de dépendance d'un filtre récursif ; le générateur de
  $V_{\mathrm{N}}$ n'emploie que des tampons circulaires ;
- `-vec`, le mode vectoriel de Faust, qui découpe le calcul en boucles sur des
  tranches de 32 échantillons.

**Biais connus**, tous défavorables à $V_{\mathrm{N}}$ sauf le dernier :

- le code scalaire applique après la forme normale une forme de calcul (IRM
  écrits par leur erreur, division par une constante écrite comme un produit,
  `sin` et `cos` d'un même argument calculés ensemble) que le générateur de
  $V_{\mathrm{N}}$ ne fait pas ;
- la régularisation `full,j,d` peut ajouter des opérations neutres ;
- le générateur de $V_{\mathrm{N}}$ n'a pas d'autre optimisation que celles
  décrites plus haut ;
- les deux parcours de $V_{\mathrm{N}}$ sont mesurés, et l'on retient le
  meilleur. Ce choix n'est pas fait par le compilateur : la section
  « Bancs paramétriques » donne la règle qui le ferait.

# Bancs paramétriques

## Les bancs

Les bancs sont écrits par `tests/vectorize/codegen/gen-banks.sh`. Chacun met
en parallèle n copies d'un même calcul, avec des coefficients différents
d'une copie à l'autre, comme dans un vrai banc :

| banc | calcul | récursion |
| :--- | :--- | :--- |
| `tanh1` | n entrées, n sorties : récursion du premier ordre avec une `tanh` dans la boucle | par voie |
| `biquad` | une entrée, n biquads (`fi.tf2`), sommés | par voie |
| `biqpar` | n entrées, n sorties : n biquads indépendants | par voie |
| `modal` | une entrée, n résonateurs à deux pôles, sommés | par voie |
| `osc` | n oscillateurs sinusoïdaux, sommés | par voie (phase) |
| `matrix` | n entrées, n sorties : une matrice n × n de gains constants | aucune |
| `fdn` | réseau de n lignes à retard bouclées par une matrice de Hadamard | à travers la matrice |

La largeur n va de 1 à 1024 (11 valeurs). Elle s'arrête à 128 pour
`matrix` et à 64 pour `fdn`, à cause du temps de compilation du code de
$V_{\mathrm{N}}$ (section « Limites »).

Commande : `tests/vectorize/codegen/run-codegen.sh bench <liste>`, options
`-vsig-reg full,j,d -vsig-prim-ext`, binaire `Source commit: 73118360f`. Les
70 programmes sont émis. Tous passent la vérification dans les deux parcours
(écart relatif au plus $2{,}7 · 10^{-13}$, pour `modal`).

## Résultats

Temps par échantillon en nanosecondes (meilleur parcours de $V_{\mathrm{N}}$
en gras), puis le gain du meilleur parcours de $V_{\mathrm{N}}$ sur `-scal` et
sur le meilleur des trois modes de Faust (en gras s'il dépasse 1,25) :

| banc | n | `-scal` | `-mcd 0` | `-vec` | éch. | tuiles | / `-scal` | / meilleur |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tanh1` | 1 | 19,6 | 19,6 | 18,4 | **19,5** | 20,5 | 1,01 | 0,95 |
| `tanh1` | 4 | 24,4 | 23,0 | 72,8 | **19,7** | 23,8 | 1,24 | 1,16 |
| `tanh1` | 16 | 88,0 | 88,3 | 280 | 48,2 | **31,6** | 2,78 | **2,78** |
| `tanh1` | 64 | 517 | 502 | 1538 | 264 | **158** | 3,28 | **3,18** |
| `tanh1` | 256 | 3982 | 3972 | 5409 | 2613 | **1110** | 3,59 | **3,58** |
| `tanh1` | 1024 | 30474 | 27559 | 24108 | 17537 | **6735** | 4,52 | **3,58** |
| `biquad` | 1 | 7,45 | 3,85 | 3,08 | **3,33** | 4,27 | 2,23 | 0,93 |
| `biquad` | 4 | 8,62 | 4,96 | 6,22 | **4,61** | 10,6 | 1,87 | 1,07 |
| `biquad` | 16 | 12,6 | 10,7 | 21,0 | **10,0** | 16,9 | 1,26 | 1,07 |
| `biquad` | 64 | 86,3 | 83,4 | 95,7 | **33,7** | 84,2 | 2,56 | **2,48** |
| `biquad` | 256 | 248 | 212 | 406 | **155** | 221 | 1,60 | **1,37** |
| `biquad` | 1024 | 2737 | 2154 | 2137 | 760 | **705** | 3,88 | **3,03** |
| `biqpar` | 1 | 7,45 | 3,85 | 3,09 | **3,33** | 4,28 | 2,23 | 0,93 |
| `biqpar` | 4 | 10,2 | 5,11 | 8,95 | **5,45** | 9,81 | 1,87 | 0,94 |
| `biqpar` | 16 | 100 | 97,9 | 27,1 | 48,5 | **29,0** | 3,46 | 0,93 |
| `biqpar` | 64 | 438 | 424 | 141 | 205 | **124** | 3,54 | 1,14 |
| `biqpar` | 256 | 4588 | 4493 | 1513 | 2245 | **875** | 5,25 | **1,73** |
| `biqpar` | 1024 | 32469 | 29651 | 6194 | 14517 | **6079** | 5,34 | 1,02 |
| `modal` | 1 | 7,44 | 3,93 | 3,05 | **3,33** | 4,16 | 2,23 | 0,92 |
| `modal` | 4 | 8,19 | 4,50 | 5,24 | **3,65** | 6,92 | 2,24 | 1,23 |
| `modal` | 16 | 11,1 | 8,24 | 18,9 | **4,61** | 7,93 | 2,40 | **1,79** |
| `modal` | 64 | 78,8 | 63,4 | 87,8 | 28,2 | **26,1** | 3,02 | **2,43** |
| `modal` | 256 | 169 | 168 | 333 | 134 | **72,9** | 2,31 | **2,31** |
| `modal` | 1024 | 1725 | 1498 | 1604 | **665** | 1164 | 2,59 | **2,25** |
| `osc` | 1 | 5,17 | 5,19 | 3,84 | **5,19** | 6,14 | 1,00 | 0,74 |
| `osc` | 4 | 24,2 | 13,9 | 10,0 | **10,6** | 11,0 | 2,29 | 0,95 |
| `osc` | 16 | 35,6 | 24,7 | 30,7 | 29,1 | **17,9** | 1,99 | **1,38** |
| `osc` | 64 | 114 | 105 | 121 | 56,1 | **47,1** | 2,43 | **2,24** |
| `osc` | 256 | 625 | 572 | 880 | 268 | **193** | 3,23 | **2,96** |
| `osc` | 1024 | 5794 | 5532 | 7482 | **1222** | 3160 | 4,74 | **4,53** |
| `matrix` | 1 | 0,09 | 0,08 | 0,21 | **0,10** | 0,21 | 0,89 | 0,88 |
| `matrix` | 4 | 0,94 | 0,91 | 0,77 | **0,80** | 0,80 | 1,17 | 0,97 |
| `matrix` | 16 | 47,2 | 46,8 | 7,67 | 116 | **8,68** | 5,44 | 0,88 |
| `matrix` | 64 | 203 | 202 | 35,5 | 568 | **57,9** | 3,51 | 0,61 |
| `matrix` | 128 | 917 | 904 | 154 | 2400 | **248** | 3,69 | 0,62 |
| `fdn` | 1 | 1,25 | 1,01 | 0,98 | 1,10 | **1,08** | 1,15 | 0,90 |
| `fdn` | 4 | 4,92 | 3,37 | 3,68 | 10,6 | **7,61** | 0,65 | 0,44 |
| `fdn` | 16 | 61,0 | 57,8 | 21,8 | 58,2 | **42,2** | 1,45 | 0,52 |
| `fdn` | 64 | 398 | 358 | 410 | 819 | **791** | 0,50 | 0,45 |

Le tableau complet (toutes les largeurs) est dans
`v3-mesures/codegen/bancs.tsv`.

## Lecture

**Les bancs récursifs par voie** (`tanh1`, `biquad`, `modal`, `osc`) sont le
cas pour lequel $V_{\mathrm{N}}$ a été fait : chaque voie est une récursion,
le temps ne peut pas être vectorisé, les voies le peuvent. Le gain sur le
meilleur mode de Faust croît avec n (corrélation de rang de Spearman entre n
et le gain : 0,98, 0,79, 0,84 et 0,98). Il est inférieur à 1 à n = 1 (de
0,74 à 0,95) et le reste à n = 2 sauf pour `tanh1`. Il dépasse 1,25 à partir
de n = 8 (`tanh1`, `modal`), 16 (`osc`) ou 32 (`biquad`). À partir de n = 64,
il est de 3,1 à 3,6 pour `tanh1`, de 1,7 à 2,4 pour `modal`, de 2,0 à 4,9
pour `osc` et de 1,2 à 3,0 pour `biquad`.

**Les biquads indépendants** (`biqpar`) donnent un gain de 0,8 à 1,7 sur
`-vec`, sans tendance nette (Spearman 0,30). `-vec` met chaque biquad dans sa
propre boucle : ces boucles ne partagent rien, et le compilateur C++ les
traite bien une à une. $V_{\mathrm{N}}$ ne gagne que lorsque les voies
partagent quelque chose : une entrée (`biquad`, `modal`) ou une sortie
(`osc`).

**Le produit par une matrice** (`matrix`) ne contient aucune récursion. Le
code de $V_{\mathrm{N}}$ est 2,4 à 5,4 fois plus rapide que `-scal` dès
n = 16, mais `-vec` reste meilleur (gain de 0,6 à 0,9). Les deux codes sont
vectorisés selon le temps. Les rassemblements de la matrice ne sont pas
parfaits : aucun opérande n'est lu directement dès n = 4.

**Le réseau de retards bouclé** (`fdn`) est le cas défavorable : `-vec` est
deux fois plus rapide à partir de n = 4. La réindexation de la matrice de
Hadamard est irrégulière : la part des opérandes lus directement tombe de
0,57 (n = 1) à 0,03 (n = 64).

**Le parcours.** Le parcours par échantillons gagne quand les vecteurs sont
étroits ; le parcours par tuiles, quand ils sont larges. Sur les 70 bancs,
la règle « par tuiles si la largeur moyenne des tableaux calculés à chaque
échantillon est au moins 12 » coûte en moyenne géométrique 7,5 % de temps de
plus que le meilleur des deux parcours. Elle se trompe nettement (plus de
30 %) sur 8 bancs : au pire d'un facteur 2,7, sur `biquad` de n = 32 à 256,
où le parcours par échantillons reste meilleur, et sur `modal` et `osc` à
n = 1024, où le parcours par tuiles se dégrade. Cette dégradation venait
d'un défaut de l'émetteur, corrigé depuis (voir les limites). Le parcours par
échantillons seul coûterait 44 %, le parcours par tuiles seul 22 %. La règle
est mise à l'épreuve sur le corpus, qui n'a pas servi à la trouver.

# Corpus réel

## Mesure

Commande : `tests/vectorize/codegen/run-codegen.sh bench <liste>` sur les
178 programmes émis, mêmes options et même binaire que pour les bancs. Pour
tenir dans le temps, les 159 derniers programmes ont été mesurés en deux
flux parallèles : l'un compile sur le cœur 0 et mesure sur le cœur 2,
l'autre compile sur le cœur 1 et mesure sur le cœur 3. Les rapports de temps
sont pris à l'intérieur d'une même exécution, ce qui les protège en partie
de ce partage.

Le gain d'un programme est celui du meilleur parcours de $V_{\mathrm{N}}$.
Le gain sur « le meilleur » compare ce parcours au meilleur des trois modes
de Faust pour ce programme. Sur un corpus, on résume les gains par leur
moyenne géométrique. Un gain supérieur à 1,25 ou inférieur à 0,8 est
significatif (section « Protocole de mesure »).

## Résultats

Sur l'ensemble du corpus, le code de $V_{\mathrm{N}}$ **n'est pas plus
rapide** :

- le gain moyen est de 1,03 sur `-scal`, 0,97 sur `-scal -mcd 0`, 1,00 sur
  `-vec` et 0,72 sur le meilleur des trois ;
- sur le meilleur des trois modes, 17 programmes gagnent plus de 25 %,
  78 perdent plus de 20 % et 83 sont entre les deux ;
- le gain ne dépend ni de la largeur moyenne W des tableaux calculés à
  chaque échantillon, ni de la part des opérandes lus directement
  (corrélations de Spearman avec le gain sur le meilleur : 0,00 et −0,05).

Trois causes, qui se recouvrent peu, expliquent ce résultat.

**Les lissages.** 56 programmes contiennent un lissage de paramètre (`IRM`,
par exemple `si.smoo` sur un curseur). Pour ce cas, `-scal` a un raccourci :
quand le lissage a atteint sa cible, la boucle ne calcule plus la récursion
et le compilateur C++ la vectorise. Le banc tient les curseurs fixes ; les
lissages atteignent donc vite leur cible, comme c'est le cas la plupart du
temps en usage réel. Le générateur de $V_{\mathrm{N}}$ n'a pas ce raccourci.
Sur ces 56 programmes, `-scal` est 1,9 fois plus rapide (gain 0,54).

**Les programmes étroits.** Pour les 122 autres programmes, le gain dépend
de W :

| largeur moyenne W | programmes | / `-scal` | / `-scal -mcd 0` | / `-vec` | / meilleur |
| :--- | ---: | ---: | ---: | ---: | ---: |
| W ≤ 1 | 55 | 1,50 | 1,12 | 0,94 | 0,85 |
| 1 < W ≤ 2 | 27 | 1,40 | 1,18 | 1,06 | 0,82 |
| 2 < W ≤ 4 | 13 | 2,08 | 1,82 | 1,10 | 1,01 |
| 4 < W ≤ 8 | 13 | 1,45 | 1,30 | 1,39 | 1,18 |
| W > 8 | 14 | 0,71 | 0,64 | 0,80 | 0,61 |
| ensemble hors lissages | 122 | 1,40 | 1,13 | 1,01 | 0,86 |

Les deux tiers du corpus (116 programmes sur 178) ont W ≤ 2 : ils n'ont
presque rien à vectoriser selon les voies. Sur ces programmes, le gain sur
`-scal` vient des tampons circulaires et non des vecteurs : de 1,4 et 1,5
contre `-scal`, il tombe à 1,1 et 1,2 contre `-scal -mcd 0`. Contre le meilleur mode de Faust, le code de
$V_{\mathrm{N}}$ perd 15 à 18 %. C'est le prix d'un générateur qui fait un
tableau par vecteur et une boucle par opération.

**Les programmes larges.** Les 14 programmes de W > 8 ont le gain le plus
faible (0,61). Ce sont presque tous des réseaux dont les voies se mêlent à
chaque échantillon : réverbérations par réseau de retards (`fdnRev`,
`reverbDesigner`, `reverb_designer`, gain 0,23 à 0,52), décodeur
ambisonique (`nfc_decoder`, 0,54), `tapiir` (0,38 et 0,45), `freeverb`, et
des matrices (`matrix`, `DNN`). Les rassemblements y sont irréguliers : 30 à
44 % seulement des opérandes sont lus directement. C'est le cas de `matrix`
et de `fdn` dans les bancs, et le résultat est le même : `-vec`, qui
vectorise selon le temps, est meilleur.

**Là où $V_{\mathrm{N}}$ gagne.** Les 17 programmes qui gagnent plus de 25 %
ont la structure des bancs récursifs : plusieurs récursions semblables,
indépendantes, qui partagent une entrée ou une sortie. Ce sont des
indicateurs de niveau par voie (`mixer`, gain 6,2 et 6,3 ; `vumeter`, 3,5 et
4,4 ; `dbmeter`, 1,2 et 1,3), des enveloppes (`noiseGate`, 1,7), un
`phaser` (1,6), un analyseur par bandes (`spectralLevel`, 1,3).

## La règle de parcours, hors échantillon

La règle trouvée sur les bancs (« par tuiles si W ≥ 12 ») coûte sur le corpus
11 % de temps en moyenne géométrique par rapport au meilleur parcours. Le
parcours par échantillons seul coûterait 15 %, le parcours par tuiles seul
36 %. Les erreurs graves de la règle (jusqu'à un facteur 14) sont des
programmes étroits **sans récursion** (`norm1`, `UITester`, `math_simp`,
`norm2`, `norm3`). Le parcours par tuiles y laisse le compilateur C++
vectoriser selon le temps. Le bon critère n'est donc pas la largeur mais
la présence de cycles : par tuiles pour ce qui n'est dans aucun cycle, par
échantillons pour les cycles étroits. Le générateur fait déjà la première
moitié de ce choix, boucle par boucle ; la seconde reste à faire.

# Verdict sur $(H_{10})$

$(H_{10})$ est **réfutée** telle qu'elle est énoncée.

- **Le gain ne croît pas avec la largeur en général.** Sur le corpus, la
  corrélation entre W et le gain sur `-scal` est de −0,13 (−0,22 hors
  lissages). Les programmes les plus larges sont ceux où le gain est le plus
  faible.
- **Il ne croît pas avec la part des rassemblements parfaits.** Sur les
  bancs récursifs, le gain croît avec n alors que la part des opérandes lus
  directement décroît (corrélations de −0,6 à −0,98). Sur le corpus, la
  corrélation est de 0,13.
- **Il n'est pas négatif sous un seuil contre `-scal`.** Hors lissages, le
  gain sur `-scal` est de 1,4 à 2,1 pour W ≤ 8. Mais ce gain vient des
  tampons circulaires, que `-scal -mcd 0` obtient aussi.

Ce qui reste vrai est plus étroit. **Le gain dépend de la structure, pas
de la largeur.** Quand les voies sont des récursions indépendantes qui
partagent une entrée ou une sortie, le gain sur le meilleur mode de Faust
croît avec le nombre de voies. Il est inférieur à 1 pour une voie et
dépasse 1,25 à partir de 8 à 32 voies. À partir de 64 voies, il va de 1,7 à
4,9 pour `tanh1`, `modal` et `osc`, et de 1,2 à 3,0 pour `biquad`. Quand le calcul
n'a pas de récursion, ou quand ses récursions passent par une matrice, la
vectorisation selon le temps de `-vec` l'emporte.

La forme à mettre à l'épreuve dans la suite est donc la suivante :

| hypothèse | énoncé | réfutée si |
| :--- | :--- | :--- |
| $(H_{10}')$ structure | le code de $V_{\mathrm{N}}$ est plus rapide que `-vec` si et seulement si les cycles calculés à chaque échantillon sont larges (au moins 8 voies) et leurs rassemblements internes parfaits ; hors des cycles, le parcours selon le temps est le meilleur | un programme à cycles larges et parfaits où `-vec` gagne, ou un programme sans tel cycle où $V_{\mathrm{N}}$ gagne de plus de 25 % |

# Le mode mixte et l'épreuve de $(H_{10}')$

Cette partie a été ajoutée le 12 décembre 2026. Elle réalise le mode mixte
proposé ci-dessus et met $(H_{10}')$ à l'épreuve.

## Le mode mixte

L'option `-vsig-cpp-mixed` (`Source commit: 620230f22`) garde la tuile du
parcours par tuiles et calcule toujours les cycles par échantillons. Elle
change deux choses :

- **la disposition hors des cycles.** Chaque tableau hors cycle est rangé
  par échantillons ou par le temps. Le choix est une coupe minimale d'un
  coût par échantillon, compté en opérations, avec VL voies par registre
  SIMD (8 en simple précision) :
  - un tableau de w voies, qui fait a opérations par voie (les opérandes
    d'une réduction moins un), coûte a w / VL par le temps et
    a ⌈w / VL⌉ par échantillons ;
  - par le temps, sa ligne à retard coûte w de plus, et chaque opérande lu
    à travers un retard aussi : une ligne est rangée voie après voie ;
  - par échantillons, une entrée coûte w de plus, une sortie 1 de plus ;
  - un opérande lu dans l'autre disposition coûte 1 par voie : c'est une
    lecture avec un pas ;
- **les boucles.** Les boucles par échantillons qui se suivent dans un ordre
  topologique choisi pour garder la même disposition aussi longtemps que
  possible partagent une seule boucle sur les échantillons de la tuile.
  Leurs tableaux deviennent des variables locales de l'échantillon.

Une **règle de latence** s'y ajoute. Quand tous les cycles ont moins de VL
voies, leur récursion est limitée par sa latence et non par ses
opérations : le reste du calcul ne coûte rien dans leur boucle. Le programme
est alors calculé échantillon par échantillon, comme avec
`-vsig-cpp-tile 1`.

Le modèle de coût et la règle de latence ont été fixés **sur les bancs
seulement** :

- une première version, sans le terme a ni la règle de latence, perdait
  17 % sur le meilleur des deux parcours ;
- le terme a corrige les sommes de toutes les voies (`osc`), qui sont des
  suites d'additions quand on calcule par échantillons ;
- la règle de latence corrige les cycles étroits.

Le corpus n'a servi qu'à la mesure finale. Sans l'option, le code produit
est identique à celui du binaire `73118360f` : vérifié sur 100 compilations,
50 programmes dans les deux parcours.

## Vérification

Avec `-vsig-cpp-mixed`, les 245 programmes du corpus donnent les mêmes 178
programmes émis et les mêmes refus. Les 178 sont justes dans le mode
mixte : l'écart relatif est d'au plus $1{,}3 · 10^{-11}$ (`violin`), et
`statespace` donne les mêmes valeurs non finies. Les 60 bancs mesurés
(n ≤ 256) sont justes aussi, à $2{,}7 · 10^{-13}$ près.

Le banc compile maintenant une sixième classe, `VsigMDsp`. Les mesures de
cette partie ont toutes été faites en deux flux parallèles, sur les cœurs 2
et 3. La mesure du corpus a été interrompue par un redémarrage de la
machine après 88 programmes ; les 90 autres ont été mesurés ensuite, avec le
même binaire.

## Ce que vaut le choix automatique

Rapport du temps de chaque code au meilleur des deux anciens parcours,
choisi après coup (moyenne géométrique) :

| code | bancs (60) | corpus (178) |
| :--- | ---: | ---: |
| parcours par échantillons | 1,49 | 1,16 |
| parcours par tuiles | 1,23 | 1,34 |
| mode mixte | **1,07** | **1,03** |
| programmes où le mode mixte perd plus de 25 % | 6 | 15 |

Le mode mixte fait donc presque aussi bien que le meilleur choix fait après
coup, sans mesure. Sur `biquad` de 16 à 128 voies, il fait mieux que les
deux parcours, de 4 à 12 %. Il reste des écarts :

- `fdn` à 2 et 4 voies : 8,9 ns contre 3,3 ns par tuiles pour `fdn-2`, d'un
  code qui ne diffère que par la disposition d'un tableau. L'écart n'est
  pas expliqué ;
- `mixer` : le mode mixte reste près du parcours par tuiles, et il est 1,5
  à 1,6 fois plus lent que le parcours par échantillons ;
- quelques petits programmes sans cycle, de l'ordre de la nanoseconde.

Contre Faust, le mode mixte donne sur le corpus un gain moyen de 1,00 sur
`-vec`, 1,05 sur `-scal` et 0,73 sur le meilleur des trois modes. Le choix
après coup donnait 0,72. **Le mode mixte rend le choix du parcours
automatique, mais il ne change pas la réponse de la première partie.**

## Le protocole

Le protocole a été écrit avant la mesure du corpus en mode mixte
(`v3-mesures/codegen/protocole-H10p.txt`). La règle de latence y a été
ajoutée par un amendement daté, après les bancs et avant le corpus.

- **Le code mesuré** est celui du mode mixte, un seul par programme. Le
  gain est $G = t_{\texttt{-vec}} / t_{\text{mixte}}$.
- **Le prédicat** $P$ : au moins une voie est dans un cycle large et
  régulier, et ces voies sont au moins la moitié des voies des cycles. Un
  cycle est large et régulier si chacun de ses tableaux a au moins 8 voies
  et si chaque opérande lu dans le cycle est une lecture directe (même
  tableau, voie j pour voie j). $P$ est calculé sur les cycles des tuiles et
  donné par la ligne d'état.
- **Première clause** : $P ⇒ G > 1{,}25$ et $¬P ⇒ G ≤ 1{,}25$. Elle est
  réfutée si, sur le corpus, plus de 10 % des programmes d'un côté
  contredisent la prédiction hors d'une bande de bruit [0,9 ; 1,4] autour
  du seuil.
- **Seconde clause** (« hors des cycles, le parcours selon le temps est le
  meilleur ») : parmi les programmes où le mode mixte range au moins un
  tableau hors cycle par échantillons, on compare le rapport
  $t_{\text{tuiles}} / t_{\text{mixte}}$. Elle est réfutée si ce rapport dépasse 1,25 pour plus
  de 10 % d'entre eux.

## Résultats

| | bancs, $P$ | bancs, $¬P$ | corpus, $P$ | corpus, $¬P$ |
| :--- | ---: | ---: | ---: | ---: |
| programmes | 30 | 30 | 13 | 165 |
| $G > 1{,}25$ | 27 | 6 | 6 | 39 |
| $G ≤ 1{,}25$ | 3 | 24 | 7 | 126 |
| contradictions hors de la bande | 0 | 4 (13 %) | 2 (15 %) | 24 (15 %) |
| moyenne géométrique de G | 2,99 | 0,90 | 1,39 | 0,97 |
| moyenne géométrique du gain sur le meilleur mode | 1,78 | 0,78 | 1,12 | 0,70 |

Seconde clause : le rangement par échantillons hors des cycles fait gagner
plus de 25 % sur le parcours par tuiles pour 8 des 25 bancs concernés
(32 %). Sur le corpus, c'est 20 des 46 programmes concernés (43 %), avec un
gain moyen de 1,24 ; il fait perdre plus de 20 % à un seul.

## Verdict sur $(H_{10}')$

$(H_{10}')$ est **réfutée**, dans ses deux clauses.

- **Première clause.** Sur le corpus, 15 % des programmes de chaque côté
  contredisent la prédiction hors de la bande de bruit, pour un seuil de
  10 %. Elle sépare pourtant bien les bancs.
- **Seconde clause.** Hors des cycles, le parcours selon le temps n'est pas
  toujours le meilleur. Les tableaux voisins d'un cycle gagnent à être
  rangés comme lui, voie après voie, car la frontière entre les deux
  dispositions coûte une lecture avec un pas par voie.

## Ce que l'échec apprend

Cette lecture est faite après coup. Elle propose des pistes et ne vérifie
rien.

- **Le sens de $(H_{10}')$ est le bon, pas sa frontière.** Le groupe $P$
  est le seul où le code de $V_{\mathrm{N}}$ bat en moyenne le meilleur mode
  de Faust (1,12 sur le corpus, 1,78 sur les bancs). Mais $P$ ne retrouve
  que 6 des 45 programmes du corpus où $G > 1{,}25$.
- **Les faux négatifs ont trois origines :**
  - **les récursions étroites.** `-vec` est battu aussi par des cycles de
    2 à 6 voies : `vumeter` (×4), `noiseGate` (×2,5), `quadEcho`, `tf_exp`,
    `multibandfilter`, et dans les bancs `tanh1` à 2 et 4 voies (×1,9 et
    ×3,7). `-vec` coupe une récursion de ses voisines, ce qui lui coûte cher
    même à faible largeur. Le seuil de 8 voies vaut contre la latence, pas
    contre `-vec` ;
  - **les cycles larges mais irréguliers.** `vocoder` (×3,5), `bells`,
    `filterBank`, `djembeMIDI`, `springreverb`, `spectralLevel`, `phaser`
    gagnent de 1,5 à 3,5, alors que moins de la moitié des voies de leurs
    cycles sont dans des cycles larges et réguliers. La régularité n'est
    pas nécessaire ;
  - **les très petits programmes sans cycle** (`midi_tester`, `prefix`,
    `UITester`, `spcap`) : le surcoût fixe de `-vec` domine.
- **Les faux positifs** sont deux petits programmes de 8 voies (`spat`, 0,87)
  et `FFT` (0,89), à la limite de la bande.

Contre `-vec`, le gain dépend donc plus de la présence de cycles que de leur
largeur ou de leur régularité. Contre le meilleur mode de Faust, aucun
critère de structure simple ne sépare les programmes : le mode mixte gagne
plus de 25 % sur 15 programmes du corpus seulement. Un prochain énoncé
devrait prédire le gain à partir du coût du modèle de la coupe, que le
compilateur calcule déjà, plutôt qu'à partir d'un seuil de largeur.

# Limites

- **Temps de compilation.** Pour `fdn` à n = 128, `clang++` ne termine pas
  en treize minutes (observé avec une version antérieure du générateur, de
  même structure). Le code de $V_{\mathrm{N}}$ y écrit une table d'indices par
  rassemblement irrégulier et une affectation par voie des copies de tuiles :
  760 Ko de C++. `matrix` et `fdn` n'ont pas été tentés au-delà de 128.
- **Couverture.** Les 53 programmes à tables ne sont pas émis.
- **Raccourcis du code scalaire.** Le générateur n'a ni le raccourci des
  lissages ni les formes de calcul que le code scalaire applique après la
  forme normale. Le banc tient les curseurs fixes, ce qui favorise le
  raccourci des lissages.
- **Bruit.** 36 programmes (26 du corpus, un sur sept, et 10 bancs) ont été
  mesurés une seconde fois, seuls sur les cœurs 2 et 3. D'une mesure à
  l'autre, un temps change de 1,6 % en médiane, de 24 % au 9ᵉ décile et
  d'un facteur 2 au plus. Le gain, rapport de temps pris dans une même
  exécution, est plus stable : 2,5 % en médiane, 12 % au 9ᵉ décile et 36 %
  au plus (`tapiir`, 0,45 puis 0,33). Trois des 36 programmes changent de
  catégorie (gain au-dessus de 1,25, entre 0,8 et 1,25, au-dessous de 0,8),
  tous près d'un seuil. Des écarts de cet ordre, de signe variable, changent
  peu une moyenne géométrique sur 178 programmes.
- **Une machine, un compilateur.** Les mesures sont faites sur une machine
  virtuelle à 4 cœurs AVX-512, avec `clang++` 18 seulement.
- **Parcours choisi après coup.** Dans la première partie, le gain retenu
  est celui du meilleur des deux parcours. Avec la règle des bancs, il
  serait plus faible de 7,5 % sur les bancs et de 11 % sur le corpus. Le
  mode mixte, qui choisit seul, perd 7 % et 3 %.
- **Écarts analysés avec des compteurs matériels.** Cette machine
  virtuelle n'a pas de compteurs. Une autre session de travail les a
  relevés sur un Zen 5 (`perf stat`, `clang++` 21.1.8, les en-têtes émis
  par le binaire `620230f22`), pour trois écarts d'un facteur 2 à 4 entre
  des codes presque identiques.
  - **`modal` et `osc` à n = 1024 par tuiles : un défaut de l'émetteur.**
    Par tuiles, `osc-1024` exécutait 28 469 instructions par échantillon,
    contre 1 693 à n = 512 : 17 fois plus pour 2 fois plus de voies. La
    cause est la réduction des sommes de toutes les voies : elle travaillait
    par blocs de 16 échantillons, mais la tuile choisie à n = 1024 n'en
    compte que 8. Aucun bloc ne tenait dans la tuile, et chaque échantillon
    passait par la boucle de reste, séquentielle sur les 1 024 opérandes, où
    l'appel à `sin` reste scalaire. Le correctif (`faust-vectoriel`
    b77aa6d) prend des blocs d'au plus une tuile. Il ne change le code
    émis d'aucun des 60 bancs et de 5 programmes du corpus seulement
    (`reverb_designer`, `graphicEqLab`, `parametricEqLab`, `fdnRev`,
    `reverbDesigner`), tous vérifiés. Mesuré ici, dans une même série,
    meilleur de trois, avant puis après : `modal-1024` par tuiles passe de
    1 583 à 440 ns par échantillon, `osc-1024` de 4 266 à 892 ns ; par
    échantillons, ils restent à 892 et 1 637 ns. Le tableau des bancs donne
    les temps d'avant le correctif. Avec une tuile de 4, `modal-1024` prend
    532 ns : réduire la tuile ne gagne rien, ce qui écarte un débordement
    du cache L1 de données comme cause principale. Sur le Zen 5, avec un
    binaire à b77aa6d, le correctif est confirmé : par tuiles, `modal-1024`
    passe de 858 à 440 ns et `osc-1024` de 2 047 à 409 ns, devant le
    parcours par échantillons (718 et 837 ns). Les défauts du cache L1 de
    données y restent autour de 200 par échantillon avant comme après :
    ils ne venaient pas de la boucle de reste, et ils ne limitent pas le
    temps. Sur cette machine, d'une série à l'autre, un même exécutable
    varie jusqu'à 30 % ; les facteurs 2 et 5 dépassent largement ce bruit. Le mode mixte range ces
    deux bancs par échantillons ; il est donc maintenant deux fois plus lent
    que le parcours par tuiles, ce que son modèle de coût ne voit pas.
  - **`fdn-2` en mode mixte : non expliqué.** 43 instructions par
    échantillon contre 17 par tuiles, 4 % seulement des opérations venues
    du décodeur, aucun défaut du cache L1 de données. Le surcoût est dans
    le code lui-même, qui ne diffère que par la disposition d'un tableau
    lu à travers des retards différents par voie. L'assembleur reste à lire.

# Conclusion

La question était : le code C++ produit à partir des vecteurs de signaux
est-il plus rapide que celui de Faust ? Réponse : **oui pour une famille
précise de programmes, non en général.**

1. **Le générateur est juste.** Les 178 programmes émis du corpus et les
   70 bancs donnent les mêmes sorties que `faust -scal`, aux arrondis près
   (au plus $1{,}3 · 10^{-11}$ en double précision).
2. **Il gagne sur les bancs de récursions parallèles.** Des filtres, des
   résonateurs, des oscillateurs ou des suiveurs d'enveloppe mis côte à côte
   sont calculés plus vite qu'avec le meilleur mode de Faust dès 8 à
   32 voies, et de 1,7 à 4,9 fois plus vite à partir de 64 voies (sauf
   `biquad`, de 1,2 à 3,0). C'est exactement ce que les vecteurs
   apportent : une récursion ne se vectorise pas selon le temps, mais 32
   récursions semblables se vectorisent selon les voies. Dans le corpus,
   `mixer` (×6) et `vumeter` (×4) en sont des exemples réels.
3. **Il perd ailleurs.** Pour un seul canal, le surcoût du générateur coûte
   environ 15 %. Pour les matrices et les réseaux de retards bouclés, `-vec`
   est 1,1 à 4 fois plus rapide. Pour les lissages de paramètres, `-scal` a
   un raccourci que le générateur n'a pas. Sur l'ensemble du corpus, le code
   de $V_{\mathrm{N}}$ est en moyenne aussi rapide que `-vec` et 28 % plus
   lent que le meilleur des trois modes de Faust.
4. **Ce qui compte, c'est la structure, pas la largeur.** L'hypothèse
   $(H_{10})$ est réfutée. Les vecteurs sont utiles **dans les cycles**,
   quand plusieurs récursions semblables s'exécutent côte à côte. Hors des
   cycles, mieux vaut laisser le compilateur C++ vectoriser selon le temps.

5. **Le mode mixte choisit seul, mais ne change pas la réponse.** Il
   calcule les cycles selon les voies et range le reste par une coupe
   minimale d'un coût. Il fait presque aussi bien que le meilleur parcours
   choisi après coup : 7 % de plus sur les bancs, 3 % sur le corpus. Sur le
   corpus, il reste aussi rapide que `-vec` en moyenne et 27 % plus lent que
   le meilleur mode de Faust.
6. **L'hypothèse $(H_{10}')$ est réfutée.** « Cycles larges et réguliers »
   désigne bien les programmes qui gagnent le plus. Mais ce critère manque
   la plupart des gagnants : des récursions étroites, des cycles larges
   irréguliers, de petits programmes. Hors des cycles, ranger comme le cycle
   voisin vaut souvent mieux que le parcours selon le temps.

Il reste à faire, dans l'ordre :

- le raccourci des lissages, qui explique à lui seul les pertes sur un
  tiers du corpus ;
- un critère de gain fondé sur le coût du modèle de la coupe, plutôt que
  sur la largeur ;
- l'explication de `fdn-2` en mode mixte, le seul écart que les compteurs
  matériels n'ont pas encore résolu ;
- un modèle de coût du mode mixte qui voie le gain du parcours par tuiles
  sur les sommes très larges (`modal`, `osc` à n = 1024).
