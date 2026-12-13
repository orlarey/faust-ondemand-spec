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

- Rien n'est émis : le gain en taille et en temps reste à mesurer sur un
  prototype. Le facteur de 6,4 de `../compression/` vient aussi du coût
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
