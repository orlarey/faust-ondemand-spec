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
- Date : 10 décembre 2026.

| fichier | contenu | commande |
| :--- | :--- | :--- |
| `bancs.tsv` | 70 bancs paramétriques, vérification et temps | `tests/vectorize/codegen/gen-banks.sh <dir> 1 2 4 … 1024`, puis `run-codegen.sh bench <liste>` (`fdn` jusqu'à 64, `matrix` jusqu'à 128) |
| `corpus-verification.tsv` | les 245 programmes du corpus de la version 3 : émis ou raison du refus, vérification | `run-codegen.sh check corpus.txt` |
| `corpus-temps.tsv` | les 178 programmes émis : vérification et temps | `run-codegen.sh bench <liste des émis>` |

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
   remplace).

Les 19 premiers programmes de `corpus-temps.tsv` ont été mesurés sur le
cœur 2 seuls ; les 159 autres en deux flux parallèles, mesurés sur les
cœurs 2 et 3.
