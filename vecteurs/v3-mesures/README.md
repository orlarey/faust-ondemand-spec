# Mesures des campagnes de la note v3

Données brutes de la section « Résultats » de `signaux-vecteurs-v3.md`.

- Binaire : dépôt `orlarey/faust-vectoriel`, branche `ccr-2142cacb-x7mc69`,
  `Source commit: ddfd6b6ea` pour les fichiers `c1` à `c6` et `resume.txt` ;
  `Source commit: d5ac26f24` pour les fichiers `c7`, `c5c`, `resume-full.txt`
  et `plant/`. Refaites avec `d5ac26f24`, les campagnes `c1` à `c5b` donnent
  les mêmes mesures, programme par programme, à l'exception des temps.
- Tests plantés : `tests/vectorize/plant/run-plant.sh` (200 programmes par
  famille, graines 1 000 à 1 199, 17 configurations).
- Commande : `tests/vectorize/run-all.sh`, puis
  `tests/vectorize/summarize.py results/<campagne>/measures.tsv`.
- Date : 9 décembre 2026.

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
| `plant/rapport.txt` | tests plantés | sortie de `tests/vectorize/plant/report.py`, une table par configuration |
| `plant/p1-defaut.tsv` … `plant/p17-propose.tsv` | tests plantés | une ligne par programme (`tests/vectorize/plant/compact.py`) |

Les fichiers `c7` et `c5c` ont deux colonnes de plus, `reg_at` (relèvements
par $(\mathrm{Reg}_@)$) et `reg_joker` (relèvements par le joker). Les colonnes
des fichiers `plant/*.tsv` sont décrites en tête de `compact.py`.

Les colonnes des fichiers TSV sont décrites dans `compiler/transform/vectorize.cpp`
(fonction `measures`) ; `us` est le temps de la vectorisation en microsecondes.
