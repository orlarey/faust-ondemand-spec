# Mesures du complément « Génération de code »

Données brutes de `generation-code-v3.md`.

- Binaire : dépôt `orlarey/faust-vectoriel`, branche `ccr-2142cacb-x7mc69`,
  `Source commit: 73118360f`.
- Options de vectorisation : `-vsig-reg full,j,d -vsig-prim-ext` (défaut de
  `run-codegen.sh`).
- Compilateur C++ : `clang++` 18.1.3, `-O3 -march=native -std=c++17` ;
  vérification en double précision avec `-ffp-contract=off`, temps en simple
  précision.
- Machine : Intel Xeon à 2,30 GHz (AVX-512), 4 cœurs, machine virtuelle.
- Date : 10 décembre 2026 ; 12 décembre 2026 pour les fichiers `-mixte`
  (`Source commit: 620230f22`).

| fichier | contenu | commande |
| :--- | :--- | :--- |
| `bancs.tsv` | 70 bancs paramétriques, vérification et temps | `tests/vectorize/codegen/gen-banks.sh <dir> 1 2 4 … 1024`, puis `run-codegen.sh bench <liste>` (`fdn` jusqu'à 64, `matrix` jusqu'à 128) |
| `corpus-verification.tsv` | les 245 programmes du corpus de la version 3 : émis ou raison du refus, vérification | `run-codegen.sh check corpus.txt` |
| `corpus-temps.tsv` | les 178 programmes émis : vérification et temps | `run-codegen.sh bench <liste des émis>` |
| `bancs-mixte.tsv` | 60 bancs (n ≤ 256), six classes dont le mode mixte | binaire `620230f22`, `run-codegen.sh bench <liste>` |
| `corpus-mixte.tsv` | les 178 programmes émis, six classes dont le mode mixte | binaire `620230f22`, `run-codegen.sh bench <liste des émis>` |
| `protocole-H10p.txt` | le protocole du test de $(H_{10}')$, écrit avant la mesure du corpus, et son amendement | |
| `correctif-reduction.tsv` | `modal-1024` et `osc-1024`, avant et après le correctif de la réduction par blocs (trois exécutions chacun) | `bench1.sh <banc> <dir> "-vsig-reg full,j,d -vsig-prim-ext"`, avec `FAUST=` le binaire `620230f22` pour « avant » ; le binaire d'après porte `Source commit: 620230f22-modified` et contient le correctif commité ensuite en b77aa6d (pour `osc-1024` et la tuile de 4, une version du correctif qui ne diffère qu'avec une tuile d'un échantillon, sans effet sur le code par tuiles) |

Une ligne par programme, colonnes séparées par des tabulations :

1. programme (chemin relatif à la racine du dépôt `faust-vectoriel`, ou nom
   du banc) ;
2. ligne d'état du générateur (`vsig-cpp: ok, …` ou la raison du refus) ;
3. `check`, puis le nombre d'entrées et de sorties, la crête de la sortie de
   `ScalDsp`, l'écart relatif de `VecDsp`, de `VsigDsp` (parcours par
   échantillons), un indicateur de valeurs non finies (`-` s'il n'y en a
   pas), le nombre de boutons et de cases à cocher, l'écart de `RingDsp` et
   celui de `VsigTDsp` (parcours par tuiles) ;
4. `bench` (ou `bench-skipped` en vérification seule), puis les temps par
   échantillon en nanosecondes de `ScalDsp` (`-scal`), `RingDsp`
   (`-scal -mcd 0`), `VecDsp` (`-vec`), `VsigDsp` et `VsigTDsp` : le
   meilleur de trois exécutions, chacune le meilleur de sept tours ;
5. `vec`, ou `novec` quand le code de `-vec` ne compile pas (`ScalDsp` le
   remplace) ;
6. dans les fichiers `-mixte` seulement, la ligne d'état du mode mixte
   (`-vsig-cpp-mixed`), qui donne aussi les tableaux rangés par
   échantillons hors des cycles, la règle de latence (`latency bound`) et
   le triplet des voies dans des cycles larges et réguliers, dans des
   cycles, et calculées à chaque échantillon.

Dans les fichiers `-mixte`, la ligne de vérification a un écart de plus (le
mode mixte) et la ligne de temps un temps de plus (`VsigMDsp`). Ils ont été
mesurés le 12 décembre 2026, en deux flux parallèles sur les cœurs 2 et 3 ;
la mesure du corpus a été interrompue par un redémarrage après
88 programmes, et les 90 autres ont été mesurés ensuite avec le même
binaire.

Les 19 premiers programmes de `corpus-temps.tsv` ont été mesurés sur le
cœur 2 seuls ; les 159 autres en deux flux parallèles, mesurés sur les
cœurs 2 et 3.
