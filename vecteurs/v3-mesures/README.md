# Mesures des campagnes de la note v3

Données brutes de la section « Résultats » de `signaux-vecteurs-v3.md`.

- Binaire : dépôt `orlarey/faust-vectoriel`, branche `ccr-2142cacb-x7mc69`,
  `Source commit: ddfd6b6ea`.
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

Les colonnes des fichiers TSV sont décrites dans `compiler/transform/vectorize.cpp`
(fonction `measures`) ; `us` est le temps de la vectorisation en microsecondes.
