# Mesures des campagnes de la note v3

Données brutes de la section « Résultats » de `signaux-vecteurs-v3.md`.

- Binaire : dépôt `orlarey/faust-vectoriel`, branche `ccr-2142cacb-x7mc69`,
  `Source commit: ddfd6b6ea` pour les fichiers `c1` à `c6` et `resume.txt` ;
  `Source commit: d5ac26f24` pour les fichiers `c7`, `c5c`, `resume-full.txt`
  et `plant/p1` à `plant/p17` (onze familles) ; `Source commit: 6f12ea79c`
  pour les fichiers `c8`, `resume-reg0.txt` et tout le dossier `plant/`
  actuel (treize familles, 21 configurations). Refaites avec `d5ac26f24`,
  puis avec `6f12ea79c`, les campagnes `c1` à `c7` donnent les mêmes
  mesures, programme par programme, à l'exception des temps ; de même les
  17 premières configurations plantées, pour les onze premières familles.
- Tests plantés : `tests/vectorize/plant/run-plant.sh` (200 programmes par
  famille, graines 1 000 à 1 199, 13 familles, 21 configurations).
- Commande : `tests/vectorize/run-all.sh`, puis
  `tests/vectorize/summarize.py results/<campagne>/measures.tsv`.
- Dates : 9 décembre 2026 ; 10 décembre 2026 pour `6f12ea79c`.

| fichier | campagne | options |
| :--- | :--- | :--- |
| `c1-validite.tsv` | 1, validité | `-vsig -vsig-d 1 -vsig-reg ac,e` (et comparaison du code produit) |
| `c2-d0.tsv` … `c2-dinf.tsv` | 2, profondeur | `-vsig-d 0`, `2`, `3`, `inf` |
| `c3-sans-reg.tsv` | 3, régularisation | `-vsig-reg none` |
| `c3b-ops.tsv` | 3, régularisation | `-vsig-reg ac,e,ops` |
| `c4-ordre-slots.tsv` | 4, ordre | `-vsig-order slots` |
| `c4b-split-chains.tsv` | phase 2 | `-vsig-split chains` |
| `c5-cout.tsv` | 5, coût | bancs `par(i, n, …)`, n = 16 … 1024 |
| `c5b-cout-ops.tsv` | 5, coût | les mêmes bancs, `-vsig-reg ac,e,ops` |
| `c6-canonicite.txt` | 6, canonicité | deux exécutions par programme, paires `canon/` |
| `resume.txt` | toutes | sortie de `summarize.py` |
| `c7-full.tsv` | 3, régularisation généralisée | `-vsig-d 1 -vsig-reg full` (et comparaison du code produit) |
| `c7b-full-d0.tsv` | 3, régularisation généralisée | `-vsig-d 0 -vsig-reg full` (idem) |
| `c7c-full-jd.tsv` | 3, régularisation généralisée | `-vsig-d 1 -vsig-reg full,j,d` (idem) |
| `c7d-d0-full-d.tsv` | 3, régularisation généralisée | `-vsig-d 0 -vsig-reg full,d` (idem) |
| `c7e-propose.tsv` | toutes les corrections | `-vsig-d 1 -vsig-reg full,j,d -vsig-order slots -vsig-split chains` (idem) |
| `c5c-cout-full.tsv` | 5, coût | les bancs, `-vsig-reg full,j,d` |
| `resume-full.txt` | campagnes `c7` et `c5c` | sortie de `summarize.py` |
| `c8-reg0-10.tsv` … `c8d-reg0-100.tsv` | 3, remplissage par des zéros | `-vsig-d 1 -vsig-reg full,j,d -vsig-reg0 β`, β = 0,1, 0,25, 0,5, 1 (et comparaison du code produit) |
| `resume-reg0.txt` | `c7c` et `c8` | sortie de `summarize.py` |
| `plant/rapport.txt` | tests plantés | sortie de `tests/vectorize/plant/report.py`, une table par configuration |
| `plant/p1-defaut.tsv` … `plant/p21-ace-reg0-25.tsv` | tests plantés | une ligne par programme (`tests/vectorize/plant/compact.py`) |

Les fichiers `c7` et `c5c` ont deux colonnes de plus, `reg_at` (relèvements
par $(\mathrm{Reg}_@)$) et `reg_joker` (relèvements par le joker). Les
fichiers `c8` en ont quatre de plus : `reg0` (zéros ajoutés par
$(\mathrm{Reg}_0)$), `reg0_sums` (sommes complétées), `red` (réductions non
simplifiées voie par voie) et `red_unif` (celles qui sont uniformes). Les colonnes
des fichiers `plant/*.tsv` sont décrites en tête de `compact.py`.

Les colonnes des fichiers TSV sont décrites dans `compiler/transform/vectorize.cpp`
(fonction `measures`) ; `us` est le temps de la vectorisation en microsecondes.
