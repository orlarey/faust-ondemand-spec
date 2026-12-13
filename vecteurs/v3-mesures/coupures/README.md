# Couper le graphe par échantillon en deux boucles

Jusqu'ici, on partait de tout découpé (une boucle par classe dans $V_{\mathrm{N}}$, ou `-vec`) et on
cherchait quoi réunir. Ce dossier essaie l'inverse : partir de la boucle unique, qui est le code
scalaire, et chercher où la couper en deux.

C'est la première étape d'un plan en trois :
1. sur les graphes déjà exportés, sans toucher au compilateur, voir combien de coupures sont
   possibles et ce qu'elles coûtent ;
2. émettre les coupures choisies ;
3. les mesurer contre le code scalaire.

## Le problème

Deux boucles s'exécutent l'une après l'autre sur une tuile de T échantillons. La seconde lit ce que
la première a calculé, à travers un tampon de T valeurs. On part du graphe par échantillon : sans
les constantes, les contrôles, les calculs par bloc ni les entrées, que chaque boucle lit
gratuitement. Une projection y est remplacée par sa définition.

Ordre
: un nœud de la première boucle a tous ses prédécesseurs dans la première boucle. La première
  boucle est fermée vers l'amont.

Récursion
: un cycle reste dans une seule boucle, sauf s'il traverse un retard constant d'au moins T. La
  valeur vient alors de la tuile précédente. Le graphe est donc réduit à ses composantes fortement
  connexes, après avoir retiré les arcs qui passent par un retard constant d'au moins T.

Prix
: un tampon par valeur calculée dans la première boucle et lue dans la seconde, quel que soit le
  nombre de ses lecteurs.

Poids d'un nœud
: une estimation de ses opérations. Une somme ou un produit à n opérandes compte n − 1 ; une
  division ou un reste, 4 ; une fonction de la bibliothèque C, 8 ; un filtre (SigFIR, SigIIR) à
  n opérandes, 2n − 3 ; un bargraphe ou un attach, 0 ; le reste, 1. W est le poids total, w₁ et
  w₂ ceux des deux boucles, et l'équilibre vaut min(w₁, w₂) / W.

Option « classes entières » (`--classes`)
: chaque classe vectorielle de $V_{\mathrm{N}}$ reste dans une seule boucle. Elle est fusionnée en
  une composante avant la réduction.

## La méthode

À germes fixés, la meilleure coupure est exacte. Il s'agit du problème de fermeture de Picard, qui
se résout par une coupe minimale :
- un arc de capacité infinie impose l'ordre ;
- le prix par valeur s'écrit x_u − ∏ x_v sur les composantes qui lisent u, avec un sommet
  auxiliaire par valeur ;
- le flot maximal est calculé par `scipy.sparse.csgraph.maximum_flow`.

Les germes viennent d'un ordre topologique pondéré, construit deux fois : par niveaux au plus tôt
(ASAP), puis au plus tard (ALAP).
- On fixe dans la première boucle les composantes situées avant β − δ, et dans la seconde celles
  situées après β + δ.
- On fait varier β de 0,05 à 0,95 et δ parmi 0, 0,05, 0,1, 0,2 et 0,3.
- Avec δ = 0, la coupe suit l'ordre lui-même, sans liberté : c'est la coupure « selon l'ordre »
  qui sert de point de comparaison.

Le front garde les candidates qu'aucune autre ne bat à la fois sur l'équilibre et sur le nombre de
tampons.

Le minimum « à équilibre au moins b » est le meilleur des candidats trouvés. Il n'est pas prouvé
optimal : la coupe est exacte pour chaque paire de germes, pas pour la contrainte d'équilibre
elle-même, qui rend le problème NP-difficile.

## Vérification

`verifie.py` compare chaque coupe à une énumération exhaustive, sur les programmes de 2 à 16
composantes. Pour chaque paire de germes, il vérifie que la coupe :
- est fermée vers l'amont ;
- contient le premier germe et évite le second ;
- a le moins de tampons parmi tous les ensembles qui satisfont ces conditions, trouvés en
  énumérant les 2^m sous-ensembles.

| graphe | programmes | coupes vérifiées | écarts |
| :--- | ---: | ---: | ---: |
| nœuds | 67 | 3 876 | 0 |
| classes entières | 83 | 5 438 | 0 |
| nœuds, faute plantée (`--fault` : prix par arc au lieu de prix par valeur) | 67 | 3 876 | 11 |

## Graphe venu d'un autre compilateur

`coupe.py` lit aussi un graphe écrit par un autre compilateur, sans fichier de boucles (`-` à sa
place). Le format est celui de `-vsig-export`, avec deux sortes de lignes en plus :

`v <variabilité> : <nœuds>`
: 0 pour une constante, 1 pour un calcul par bloc, 2 pour un calcul par échantillon. Un nœud
  absent vaut 2.

`m <nœud> <minimum>`
: une borne inférieure de la durée du retard `<nœud>` quand elle n'est pas une constante. Sans
  elle, le retard compte comme plus court que T.

La docstring de `coupe.py` décrit le format complet. `exemple-format.txt` est un petit graphe dans
ce format : deux filtres de part et d'autre d'un retard réglé par un curseur, borné à 200
échantillons au moins. Avec la ligne `m`, le retard ne contraint plus l'ordre : on obtient 4
niveaux et une coupure d'équilibre 0,33 pour un tampon. Sans elle, on obtient 5 niveaux et 0,17
pour un tampon.

```sh
python3 coupe.py exemple-format.txt -
```

## Reproduire

```sh
cd ../graphe-classes && ROOT=<faust-vectoriel> ./exports-corpus.sh <dir>   # graphes et boucles
cd ../coupures
python3 coupe.py --corpus <dir> corpus-noeuds.tsv
python3 coupe.py --corpus <dir> corpus-classes.tsv --classes
python3 synthese.py corpus-noeuds.tsv corpus-classes.tsv > synthese.txt
python3 verifie.py <dir> ; python3 verifie.py <dir> --classes ; python3 verifie.py <dir> --fault
python3 coupe.py <dir>/<programme>.txt <dir>/<programme>-b0.loops       # le front d'un programme
```

- Exports : faust-vectoriel 9dc9bd8 (`Source commit: 9dc9bd841`), `-vsig-d 1 -vsig-reg none`.
- Outils : Python 3.13, numpy 2.5.3, scipy 1.18.1.
- Tuile : T = 128. Avec T = 64, seuls 3 programmes sur 167 changent (oteyPianoV2, dattorro, harpe).
- Corpus : les 178 programmes de `../graphe-classes/corpus.txt`. 167 font du travail par
  échantillon, et 51 en font au moins 200 opérations pondérées. Les chiffres ci-dessous portent sur
  ces 51.
- Le compilateur n'est pas modifié : aucun test sémantique, aucun Gate 1.

## Résultats

| | nœuds | classes entières |
| :--- | ---: | ---: |
| composantes : médiane (quartiles) | 271 (134 – 574) | 80 (25 – 243) |
| plus grand niveau, une antichaîne : médiane (max) | 26 (175) | 6 (64) |
| candidates distinctes : médiane | 49 | 28 |
| points du front : médiane (max) | 5 (12) | 4 (11) |
| aucune coupure d'équilibre ≥ 0,25 | 5 | 8 |
| équilibre ≥ 0,25 : tampons, médiane (quartiles) | 6 (1 – 11) | 6 (1 – 16) |
| équilibre ≥ 0,25 : programmes à 1 tampon au plus / 8 au plus | 13 / 30 sur 46 | 12 / 26 sur 43 |
| équilibre ≥ 0,25 : selon l'ordre / coupe minimale, médiane (quartiles) | 2 (1,31 – 3) | 1,88 (1 – 3) |
| équilibre ≥ 0,40 : tampons, médiane (quartiles) | 12 (6 – 19) | 13 (2 – 29) |
| tampons / valeurs lues d'une composante à une autre (≥ 0,25), médiane | 3,5 % | 4,3 % |

Les cinq programmes qu'on ne peut pas couper :

| programme | part du travail dans la plus grosse composante |
| :--- | ---: |
| fdnRev | 0,98 |
| reverbDesigner | 0,98 |
| tests reverb_designer | 0,99 |
| zitaRevFDN | 0,96 |
| tests zita_rev1 | 0,74 |

Classes entières contre nœuds, à équilibre ≥ 0,25, sur 43 programmes :
- le même nombre de tampons dans 29 cas ;
- en médiane, 0 tampon de plus (au plus 20) ;
- 3 programmes ne se coupent plus : freeverb, bells et djembeMIDI.

Le détail par programme est dans `corpus-noeuds.tsv` et `corpus-classes.tsv`. La colonne
`front_points` donne le front, sous la forme équilibre/tampons.

## Lecture

1. **On ne peut pas tout énumérer, et on n'en a pas besoin.**
   - Le plus grand niveau des composantes est une antichaîne : chacune de ses parties engendre une
     coupure distincte. Il y a donc au moins 2^26 coupures possibles en médiane, et au moins 2^175
     au maximum.
   - Le front, lui, est petit : 5 points en médiane, 12 au plus. On peut compiler et mesurer
     chaque point.
2. **Les coupures bon marché existent.**
   - À équilibre ≥ 0,25, la moitié des programmes se coupe pour 6 tampons ou moins, soit 3,5 % des
     valeurs qui passent d'une composante à une autre.
   - 13 programmes se coupent pour un seul tampon. Ce sont des étages en série : les « Lab »
     (graphicEqLab, gateCompressor, vcfWahLab…), parametric_eq, virtual_analog_oscillators. Le
     signal audio entre deux étages est la seule valeur à stocker.
   - La coupe minimale demande en médiane deux fois moins de tampons que la coupure selon l'ordre
     au même équilibre, et jusqu'à 9 fois moins.
3. **Les récursions limitent l'équilibre.**
   - Dans les cinq réverbérations à réseau de retards, une seule composante porte 74 à 99 % du
     travail.
   - La cause : chacun a 16 lignes à retard dont la longueur n'est pas une constante dans
     l'export. Elle vient d'un curseur (fdnRev, reverbDesigner, reverb_designer) ou d'une
     expression constante que l'export n'évalue pas (zitaRevFDN, zita_rev1). L'outil ne sait donc
     pas que ces longueurs restent au-dessus de T, et les traite comme courtes.
   - Une borne inférieure des intervalles de retard, que Faust calcule, ou l'évaluation des
     expressions constantes, rendrait ces programmes coupables.
4. **Garder les classes entières coûte peu,** sauf quand une classe lie la récursion au reste :
   freeverb, bells, djembeMIDI.
   - Sur le graphe des classes, la recherche exhaustive devient possible pour 11 programmes sur
     51, ceux qui ont au plus 20 composantes.
   - Pour les autres, il faut la coupe minimale.

## Limites

- **Aucun gain n'est modélisé.** L'équilibre sert de substitut au budget du cache d'opérations et
  ne dit pas qu'une coupure rapporte. Le front donne les candidates à mesurer, pas un choix.
- **Le prix d'un tampon est le même pour toute valeur.** Un nœud bon marché (une lecture de ligne,
  une négation) pourrait être recalculé dans la seconde boucle plutôt que stocké.
- **Les poids sont estimés sur le graphe de la forme normale,** pas sur le code C++. La calibration
  de `../estimateur/` porte sur les opérations du code C++.
- **Un retard dont la longueur n'est pas une constante est traité comme court.**
- **Le graphe est celui de la forme normale de V_N, pas celui du code scalaire de `-ls-zones`.**
  Pour émettre ces coupures (étape 2), il faut une correspondance entre les nœuds des deux.

## Sur la page

La page `../graphe-classes/` affiche la coupe en deux des cinq exemples, dans tous les réglages :
- en bleu, la première boucle ; en orange, la seconde ;
- un contour rouge marque une valeur écrite dans un tampon, et une arête rouge sa lecture.

Il y a trois choix :
- équilibre ≥ 0,25 ;
- équilibre ≥ 0,40 ;
- classes entières, à équilibre ≥ 0,25.

Le panneau des statistiques donne le front de l'exemple.
