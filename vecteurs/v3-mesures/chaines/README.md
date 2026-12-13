# Potentiel des chaînes de classes

Une même suite d'opérations appliquée à un vecteur se présente, dans la
forme normale vectorielle à d = 1, comme une suite de classes. Chacune
porte une seule opération et lit la précédente par un rassemblement.
L'émetteur par tuiles donne à chaque classe un tableau et une boucle,
sauf une fusion restreinte : un tableau lu à un seul endroit, sans ligne,
hors cycle et d'expression simple, est substitué là où il est lu.

Une **chaîne** est un ensemble de classes qu'une seule boucle calculerait
ensemble, avec ses valeurs intermédiaires dans des registres. Son corps
est un supercombinateur : un terme clos dont les paramètres sont les
rassemblements qui entrent dans la chaîne. Cette mesure compte, sur le
corpus et sans rien émettre, combien de boucles resteraient si l'on
fusionnait les chaînes.

## Définition

Les compteurs sont calculés par `-vsig-tsv`, colonnes `ch_*`
(`orlarey/faust-vectoriel` d12eeed).

**Classe d'opération.** C'est une classe de nœuds `kPrim`, `kAC` ou
opaques, calculée à chaque échantillon. Les retards et les préfixes en
sont exclus : ce sont des lectures de ligne. Les constantes, les
contrôles, les entrées et les projections de groupes récursifs sont des
entrées des chaînes.

**Lecture fusionnable.** La lecture d'une classe p par une classe
d'opération c est fusionnable dans trois cas :

- *parfaite* : le rassemblement ne lit que p, voie j pour voie j, sur
  toute sa largeur ;
- *diffusion* : il ne lit que p, et p n'a qu'un membre ;
- *réduction* : c est une réduction non zippée dont tous les membres ont
  la même arité, et elle lit p seule, dans l'ordre, sur toute sa largeur.

Toute autre lecture n'est pas fusionnable, par exemple un rassemblement
qui mêle plusieurs classes ou qui permute les voies.

**Racine.** Une classe est stockée, c'est-à-dire qu'elle est une racine,
dans les cas suivants :

- elle est opaque ;
- elle est lue par une sortie, par la définition d'un groupe récursif ou
  par un retard (elle écrit alors sa ligne) ;
- elle est lue par une lecture non fusionnable.

**Deux politiques** encadrent le potentiel :

- **P1, sans partage.** Une classe lue par plus d'un consommateur est
  aussi une racine. Les chaînes sont des arbres, et aucune opération
  n'est recalculée.
- **P2, avec recalcul.** Seules les racines ci-dessus sont stockées. Une
  classe partagée est recalculée dans chaque racine qui l'atteint. Le
  travail est compté en voies, une fois par racine.

Le nombre de boucles d'une politique est son nombre de racines.

## Commandes

Le binaire porte `Source commit: fd4beeafc-modified`, c'est-à-dire le
contenu de d12eeed. Les campagnes sont lancées depuis la racine du dépôt
`faust-vectoriel` :

```
L=$(cat tests/vectorize/corpus-examples.txt tests/vectorize/corpus-impulse.txt | sed "s|^|$PWD/|")
tests/vectorize/campaign.sh chMA   "-vsig-d 1   -vsig-reg full,j,d -vsig-prim-ext" $L
tests/vectorize/campaign.sh chM<d> "-vsig-d <d> -vsig-reg none     -vsig-prim-ext" $L   # d = 1, 2, 3, 4, inf
python3 chaines.py > chaines.tsv
```

Pour chaque réglage, 244 programmes sont vectorisés et le critère tient.
Toutes les colonnes des campagnes de `../compression/`, sauf le temps,
sont identiques. Le code émis par tuiles est identique à celui de
`../compression/` sur les 8 programmes comparés (`freeverb`, `matrix`,
`APF`, `bells`, `graphicEqLab`, `fdnRev`, `oneSourceToStereo`,
`spectralLevel`), et la comparaison détecte une modification ajoutée à la
main.

`emetteur-d1.tsv` reprend, pour d = 1, la ligne d'état de `vsig-cpp` de
la mesure des tailles de `../compression/`. On y lit les tableaux émis,
les tableaux substitués et les boucles.

## Résultats (`chaines.tsv`)

| réglage | classes d'op. | boucles P1 | op. par boucle | boucles P2 | op. par boucle | voies non stockées (P1) | travail P2 | lectures non fusionnables |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A : d = 1, `full,j,d` | 16 806 | 6 763 | 2,48 | 5 364 | 3,13 | 48,0 % | × 1,34 | 5 814 |
| d = 1 | 16 942 | 6 793 | 2,49 | 5 345 | 3,17 | 48,3 % | × 1,35 | 5 690 |
| d = 2 | 18 237 | 6 686 | 2,73 | 4 851 | 3,76 | 52,6 % | × 1,71 | 4 738 |
| d = 3 | 19 726 | 7 165 | 2,75 | 5 171 | 3,81 | 54,0 % | × 1,85 | 5 039 |
| d = 4 | 22 091 | 7 847 | 2,82 | 5 654 | 3,91 | 53,0 % | × 1,84 | 5 632 |
| d = ∞ | 34 752 | 10 884 | 3,19 | 5 805 | 5,99 | 58,5 % | × 7,05 | 4 175 |

À d = 1, on compte 15 328 lectures parfaites, 257 diffusions et 121
réductions fusionnables.

**Par rapport à ce que fait déjà l'émetteur.** On se place à d = 1, sur
les 178 programmes émis :

- ces programmes ont 12 672 classes d'opération ;
- l'émetteur en substitue déjà 5 640 tableaux, ce qui laisse environ
  7 032 boucles ;
- P1 en laisserait 5 300, soit 25 % de moins ;
- P2 en laisserait 4 249, soit 40 % de moins.

Lecture :

1. **Les chaînes divisent par 2,5 à 3,2 le nombre de boucles des classes
   d'opération.**
   - À d = 1, sans partage, une boucle porterait 2,5 classes en moyenne,
     et 48 % des voies calculées à chaque échantillon ne seraient plus
     écrites en mémoire.
   - Avec recalcul, on obtient 3,2 classes par boucle, au prix de 35 %
     d'opérations en plus.
2. **Mais l'émetteur en capte déjà une bonne part.** Sa substitution est
   une forme restreinte de P1 : un seul lecteur, pas de ligne, hors
   cycle, expression simple. Au-delà, les chaînes retirent encore 25 %
   (P1) à 40 % (P2) des boucles. Le gain est réel, mais il n'est pas d'un
   ordre de grandeur.
3. **Ce qui borne les chaînes, ce sont les lectures non fusionnables et
   le partage.**
   - À d = 1, 5 690 lectures mêlent plusieurs classes ou permutent les
     voies ; chacune coupe une chaîne.
   - Passer à d = 2 en retire 952 (4 738). C'est le réglage qui laisse le
     moins de boucles sans partage (6 686), bien qu'il ait plus de classes.
   - Au-delà, le nombre de classes croît plus vite que les chaînes ne
     s'allongent.
4. **L'affinage et les chaînes sont complémentaires.**
   - Un affinage classe par classe, qui ne coupe que pour rendre des
     rassemblements parfaits, allonge les chaînes.
   - Les chaînes, elles, rendent la profondeur sans rien couper.
   - À d = ∞, la partition est faite des chaînes complètes jusqu'aux
     entrées. Elle laisse 5 805 boucles avec recalcul, mais au prix d'un
     travail multiplié par 7 : les sous-arbres partagés y sont recalculés
     partout.
5. **Le recalcul doit être borné.** À d = 1, le partage est modéré (× 1,35
   en P2). Une politique intermédiaire, qui ne recalcule que les
   producteurs partagés de petit corps, se placerait entre P1 et P2.

## Limites

- La mesure ci-dessus n'émet rien ; le prototype de la section suivante
  mesure la taille et le temps d'une première forme. Le facteur de 6,4 de `../compression/` vient aussi du coût
  de chaque tableau de tuile, que les chaînes ne suppriment que pour les
  voies non stockées.
- La comparaison avec l'émetteur est approchée. Ses tableaux sont des
  classes coupées par cadence et par profondeur d'évaluation, et ses
  boucles sont comptées autrement.
- Une classe dont un membre est calculé à chaque échantillon compte tout
  entière comme classe d'opération. C'est pourquoi le nombre de voies
  varie un peu selon d (56 921 à d = 1, 56 785 à d = ∞).
- La pression sur les registres n'est pas modélisée : une chaîne longue,
  avec beaucoup d'entrées vivantes, devra peut-être être coupée.
- Dans les cycles, les classes partagent déjà la boucle par échantillon.
  Les chaînes y suppriment des tableaux, pas des boucles.

## Prototype : fusion par substitution avec recalcul

### Ce que fait l'émetteur, et ce que le prototype ajoute

Dans l'émetteur par tuiles, les registres SIMD portent les **échantillons**
de la tuile ; l'indice de voie j est une boucle scalaire extérieure. Il
substitue déjà l'expression d'un tableau là où il est lu quand ce tableau :

- n'a qu'un lecteur ;
- n'écrit pas de ligne ;
- est hors des cycles ;
- a une expression simple.

Comme j n'est qu'un indice, cette substitution traverse n'importe quel
rassemblement d'une seule classe, permutations comprises. La contrainte
« lecture parfaite » de la mesure ci-dessus ne vaut que si l'on vectorise
sur les voies.

L'option `-vsig-cpp-fuse-budget b` (`orlarey/faust-vectoriel` 90433ba,
puis 6bce67a) substitue aussi un tableau **lu plusieurs fois** : plusieurs
lecteurs, ou une voie lue deux fois. Il est alors recalculé à chaque
lecture, si le travail ajouté reste dans b par voie :

- le travail ajouté vaut coût × (lectures − w) / w ;
- le coût d'une voie est celui de ses opérations, plus celui des tableaux
  substitués en elle ;
- dans 90433ba, chaque opération coûte 1 ;
- dans 6bce67a, les opérations sont pondérées en additions : une division
  4, un reste 8, une fonction 20 (sauf `abs`, `min`, `max` et les
  arrondis, qui coûtent 1).

Avec b = 0, le défaut, le code émis par tuiles est identique à celui de
fd4beea sur les 178 programmes émis, pour les deux versions.

### Commandes

On reste à d = 1 sans régularisation (`-vsig-d 1 -vsig-reg none
-vsig-prim-ext`). Les deux binaires portent `Source commit: d12eeed37-modified` ;
leur contenu est celui de 90433ba et de 6bce67a. Le compilateur C++ est
`clang++` 18.1.3, et la machine un Xeon à 2,30 GHz (AVX-512, quatre cœurs).

```
tests/vectorize/codegen/run-codegen.sh check <liste> <dossier> "-vsig-d 1 -vsig-reg none -vsig-prim-ext -vsig-cpp-fuse-budget <b>"
ROOT=<faust-vectoriel> ./fusion-tailles.sh <liste> <dossier> 2 8 32          # 90433ba : 2 8 1000000
ROOT=<faust-vectoriel> ./fusion-temps.sh <moitié de la liste> <cœur> <fichier> 0 8   # deux flux, cœurs 2 et 3
python3 fusion.py > fusion-synthese.txt
```

La liste est celle des 178 programmes émis (`emetteur-d1.tsv`). Les temps
ne portent que sur les programmes dont le budget 8 change le code : 94 avec
90433ba, 91 avec 6bce67a. Pour chacun, `bench1.sh` est lancé au budget 0
puis au budget 8, sur le même cœur. Le temps de `ScalDsp`, dont le code ne
change pas, mesure le bruit.

| fichier | contenu |
| :--- | :--- |
| `fusion-verification-90433ba-b1e6.tsv`, `fusion-verification-6bce67a-b8.tsv` | `run-codegen.sh check`, budget illimité (10⁶) et budget 8 |
| `fusion-tailles-90433ba.tsv`, `fusion-tailles-6bce67a.tsv` | taille de compute() par budget (référence au budget 0 : `../compression/tailles.tsv`, d = 1) |
| `fusion-temps-90433ba.tsv`, `fusion-temps-6bce67a.tsv` | `bench1.sh`, budgets 0 et 8 |
| `fusion-synthese.txt` | sortie de `fusion.py` |

### Résultats

**Vérification.**

- Le critère tient sur les 178 programmes pour les deux versions. L'écart
  relatif maximal vaut 1,29 · 10⁻¹¹ (`violin`), comme sans fusion.
- Une opération changée à la main dans une expression substituée de
  `oneSourceToStereo` donne un écart de 1,75 : la vérification le détecte.
- Les tests d'impulsion (Gate 1) n'ont pas été lancés.

**Taille de compute()**, rapport au budget 0 sur les 178 programmes. Le
code scalaire est identique d'une mesure à l'autre.

| version | b = 2 | b = 8 | b = 32 | b = 10⁶ |
| :--- | ---: | ---: | ---: | ---: |
| 90433ba (coût non pondéré) | 0,957 | 0,928 | | 1,180 |
| 6bce67a (coût pondéré) | 0,963 | 0,957 | 0,954 | |

**Temps de `VsigTDsp`, budget 8 contre budget 0.**

| version | programmes | moyenne géométrique | médiane | plus rapides de 5 % | plus lents de 5 % | bruit (`ScalDsp`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 90433ba | 94 | 1,060 | 1,013 | 13 | 29 | 0,996 |
| 6bce67a | 91 | 1,004 | 0,999 | 13 | 15 | 1,003 |

Lecture :

1. **Le recalcul non pondéré réduit la taille, mais ralentit.**
   - Le code diminue de 7 % au budget 8 et le temps augmente de 6 %.
   - Les pertes viennent de fonctions recalculées. Par exemple,
     `sallenKeyOnePole` recalcule deux fois `tan(pow(…))` et passe de 43 à
     71 ns.
   - Sans borne, le code grossit de 18 %.
2. **Pondéré, le recalcul est neutre en temps et gagne 4 % en taille.**
   - Les gains atteignent 20 % (`flanger`, `oneSourceToStereo`, `harpe`).
   - Les pertes restent : `springreverb` × 1,50, `wfs` × 1,40,
     `sawtoothLab` × 1,15.
   - Le nombre de programmes où `VsigTDsp` bat `ScalDsp` ne change pas :
     10 sur 91.
3. **Dans cet émetteur, le levier est faible : la substitution existante
   prend déjà l'essentiel des chaînes.**
   - Parmi les tableaux par temps que la règle actuelle ne fusionne pas,
     1 565 ne sont bloqués que par le partage. Les autres le sont par une
     expression qui n'est pas simple (256, surtout des réductions), par une
     sortie (206), par une ligne (176) ou parce que ce sont des entrées
     (219). Ces comptes viennent d'un diagnostic temporaire, non commité,
     lancé avec un budget illimité.
   - Le reste du travail par échantillon est dans les boucles des
     récursions, où les tableaux sont déjà locaux à l'échantillon.
4. **La chaîne au sens d'une suite d'opérations sur des vecteurs relève
   d'un autre axe.** Il faudrait vectoriser sur les voies, la boucle sur j
   en SIMD dans la boucle des échantillons. C'est ce que faisait
   l'expérience à la main sur `2dKirchhoffThinPlate` (`../classes-kirchhoff/`),
   et c'est là que la contrainte « lecture parfaite ou diffusion »
   s'applique. Le prototype de cette émission reste à faire : il porterait
   sur les boucles par échantillon (mode mixte, et cycles).
