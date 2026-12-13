# Estimer la taille statique de la boucle par échantillon

Le budget du cache d'opérations de Zen 5 se compte en instructions de la boucle chaude, environ
4 400 (`LES-CLASSES-VECTORIELLES.md`, dépôt `orlarey/faust-migration`). Faust ne voit pas ces
instructions. Il doit les estimer à partir des opérations de sa forme de calcul.

Ce dossier calibre une telle estimation sur le code scalaire de Faust. On met en regard :
- les opérations de la boucle par échantillon, comptées dans la source C++ ;
- la taille statique de cette boucle, relevée dans le code objet produit par clang et par g++.

La taille statique ne dépend que du compilateur et de `-march`, pas du processeur : cette
calibration n'a pas besoin de rizen. Elle répond à la question a de la session « Clock logic »
(`LES-ZONES-ET-LES-CLASSES.md`, faust-migration 3fd73d8).

## Méthode

`gen.sh` traite les 178 programmes de `../graphe-classes/corpus.txt` (96 `examples/`,
82 `tests/`).

Code scalaire de Faust
: `faust -lang cpp -single -t 0 -nost`. Avec `-nost`, il n'y a qu'une boucle par échantillon,
  sans le régime établi. Par défaut, 56 programmes en ont deux (établie et non établie), et
  l'appariement entre la source et le binaire devient ambigu.

Compilation
: `wrap.cpp` inclut la classe seule et la compile avec `-O3 -march=znver4`, l'architecture la
  plus proche de Zen 5 que connaissent clang 18 et g++ 13. Le désassemblage vient d'`objdump`.

Côté source, `calib.py` compte le corps du premier `for (int i0` de `compute`, avec les règles
de `tools/loopops.py` de faust-migration :

`arith`
: additions, multiplications, négations, comparaisons, sélections, opérations entières,
  conversions.

`div`, `calls`
: divisions ; appels `std::` et `mydsp_faustpower`.

`idx`
: les opérations dans les indices de tableaux, soit l'adressage des lignes à retard
  `(IOTA0 - k) & masque`. Un appel `faust_wrap_` compte pour une.

opérations pondérées
: `arith + idx + 4 div + 8 calls`.

Côté binaire, la boucle par échantillon est la plus grande composante fortement connexe du
graphe de flot de `mydsp::compute`, comptée en instructions et en octets. On la compte ainsi
pour une raison mesurée : g++ disperse les blocs de la boucle et les relie par des `jmp`
arrière, si bien que « le plus grand saut arrière » donnait de faux résultats avec g++.

Trois contrôles :
- sur un graphe construit à la main (une boucle de trois blocs non contigus), le détecteur
  compte 7 instructions et 30 octets ;
- si l'on fait sortir de la boucle le bloc qui y revenait, il en compte 5 ;
- sur lowShelf avec g++, il trouve les 16 instructions de la boucle lue dans le désassemblage.

Deux estimateurs, évalués en validation croisée (on laisse un programme de côté) :
- **un facteur** : instructions = a × opérations pondérées ;
- **moindres carrés** sur les six variables.

## Reproduire

```sh
ROOT=<faust-vectoriel> ./gen.sh <dir>                       # znver4, sans -ffast-math
ROOT=<faust-vectoriel> XFLAGS=-ffast-math ./gen.sh <dir2>
python3 calib.py <dir> calibration-znver4.tsv > synthese-znver4.txt
python3 calib.py <dir2> calibration-znver4-fastmath.tsv > synthese-znver4-fastmath.txt
```

- Compilateur Faust : faust-vectoriel 9dc9bd8 (`Source commit: 9dc9bd841`).
- Compilateurs C++ : clang++ 18.1.3 et g++ 13.3.0 (Ubuntu 24.04).
- Machine de génération : Intel Xeon, machine virtuelle. Elle n'intervient pas dans les tailles
  statiques.
- Date : 13 décembre 2026.
- Les 178 programmes passent, avec les deux compilateurs et les deux jeux d'options.
- Aucun saut indirect dans les boucles.
- Le compilateur Faust n'est pas modifié : aucun test sémantique, aucun Gate 1.

## Résultats

Sur les petites boucles, clang déroule la boucle (karplus : 267 instructions avec clang, 47 avec
g++), et le rapport aux opérations perd son sens. Les chiffres ci-dessous portent donc sur les
51 programmes d'au moins 200 opérations pondérées. Les synthèses donnent aussi le seuil de 20.

| | clang 18 | g++ 13 | clang 18 `-ffast-math` | g++ 13 `-ffast-math` |
| :--- | ---: | ---: | ---: | ---: |
| facteur a (moindres carrés) | 1,16 | 1,28 | 1,14 | 1,32 |
| instructions / opérations : médiane | 1,16 | 1,24 | 1,11 | 1,36 |
| p10 – p90 | 0,95 – 1,53 | 1,00 – 1,77 | 0,86 – 1,59 | 0,82 – 1,70 |
| maximum | 1,77 | 2,63 | 1,83 | 2,47 |
| erreur d'un facteur : médiane / p90 | 17 % / 32 % | 20 % / 49 % | 21 % / 36 % | 21 % / 60 % |
| erreur des moindres carrés : médiane / p90 | 5 % / 25 % | 12 % / 44 % | 10 % / 35 % | 7 % / 29 % |
| boucles au-dessus de 4 400 | 2 | 4 | 3 | 4 |
| un facteur : trouvées, manquées, fausses alertes | 2, 0, 2 | 3, 1, 1 | 3, 0, 0 | 3, 1, 3 |

Rapport g++ / clang de la taille de la boucle, sur les mêmes 51 programmes :
- sans `-ffast-math` : médiane 1,09, p10 – p90 de 1,02 à 1,37, en instructions ;
- en octets : médiane 1,14 ;
- avec `-ffast-math` : médiane 1,13.

Contrôle sur 2dKirchhoffThinPlate, hors corpus, généré de la même façon :

| | opérations pondérées | estimation (un facteur) | instructions de la boucle | instructions exécutées sur rizen (faust-13) |
| :--- | ---: | ---: | ---: | ---: |
| clang | 4 022 | 4 666 | 4 779 (clang 18) | 4 620 (clang 21) |
| g++ | 4 022 | 5 148 | 5 205 (g++ 13) | 5 250 (g++ 15) |

Pour du code scalaire sans boucle intérieure, chaque instruction de la boucle s'exécute une fois
par échantillon. Les tailles statiques relevées ici concordent avec les instructions exécutées
que faust-13 a mesurées, à 3 % près.

## Lecture

1. **Un facteur par compilateur suffit pour un premier budget :** a ≈ 1,16 pour clang et
   a ≈ 1,28 pour g++, en instructions par opération pondérée.
   - L'erreur est de 17 à 21 % en médiane et de 32 à 60 % au 9e décile.
   - Les moindres carrés réduisent l'erreur médiane, mais leurs poids changent de signe d'un jeu
     d'options à l'autre (variables corrélées). On ne peut pas les reprendre tels quels.
2. **Avec une marge au 9e décile,** le budget de la boucle chaude vaut environ :
   - 4 400 / 1,53 ≈ 2 900 opérations pondérées pour clang ;
   - 4 400 / 1,77 ≈ 2 500 pour g++.
3. **Le facteur 1,5 entre g++ et clang n'est pas général.** Sur ce corpus, la boucle de g++ ne
   compte que 1,09 fois plus d'instructions en médiane (1,14 en octets). Le 1,5 vient des bancs
   de biquads de faust-13 (seuil à N ≈ 240 biquads pour g++ contre 350 pour clang). Il dépend du
   programme.
4. **Les écarts les plus forts sous g++** sont des programmes à lignes à retard ou à
   rotations d'états : harpe ×2,63, priority1 ×2,50, karplus32 ×2,50, bells ×2,09. Le compte
   `idx` les réduit, sans les supprimer.

## Les trois pires cas de `-ls-zones` sous g++

Taille de la boucle par échantillon du code scalaire, `-nost`, znver4, sans `-ffast-math` :

| programme | opérations pondérées | clang 18 | g++ 13 |
| :--- | ---: | ---: | ---: |
| midi_tester | 1 | 7 | 5 |
| karplus (tests/impulse-tests) | 20 | 267 | 47 |
| harpe | 279 | 341 | 734 |

Aucune de ces boucles n'approche 4 400. Pour que la falaise explique les facteurs ×3,4, ×3,4
et ×2,3 de `-ls-zones` sous g++, il faudrait que l'émission par zones multiplie la taille du
code d'un facteur 6 à 900.
- Pour harpe, la rotation des historiques peut faire grossir le code : relever la limite de 16
  à 64 l'a rendu 3 fois plus lent. Il faut mesurer la taille des boucles de zone elles-mêmes.
- La boucle de midi_tester ne fait presque rien. Son temps est ailleurs, sans doute dans la
  partie par bloc ou par tranche.

## Limites

- **Code scalaire seulement.** Les boucles de zone de `-ls-zones` et les boucles par tuiles de
  $V_{\mathrm{N}}$ ne sont pas mesurées. Le facteur a pourrait différer pour une boucle sur les
  voies.
- **Le comptage se fait sur la source C++, pas sur la forme de calcul.** Les opérations de la
  forme de calcul devraient être proches, mais ce n'est pas vérifié.
- **g++ duplique parfois la boucle** (versions selon les alias, par exemple fdnRev : 7 113 et
  7 101 instructions). On ne compte que la plus grande copie, alors que les deux occupent le
  cache d'instructions.
- **La taille statique ne suffit pas.** Le seuil de 4 400 est mesuré par faust-13 sur des bancs
  de biquads. Sa validité pour d'autres programmes, et pour une boucle par tranche, reste à
  établir avec les compteurs de rizen.
