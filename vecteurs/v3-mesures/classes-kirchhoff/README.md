# Expérience à la main des classes vectorielles sur 2dKirchhoffThinPlate

Cette expérience est la « Première expérience » de la proposition
`LES-CLASSES-VECTORIELLES.md` (dépôt `orlarey/faust-migration`, commit
77974d2). On choisit classe par classe entre une boucle sur les voies et le
code scalaire déroulé. On le fait à la main sur le code émis, sans modifier
le compilateur.

## Le programme

`examples/physicalModeling/fds/2dKirchhoffThinPlate.dsp` est une plaque de
20 × 10 = 200 points. Dans la boucle par échantillon, le code de
`faust -scal` contient, pour chaque point n :

- l'entrée, `fSlowK * fTemp1` : le poids du point, calculé une fois par
  bloc, fois l'impulsion ;
- le terme propre, `(fConst14 * fRecN[2] + fConst18 * fRecN[1])` ;
- le terme partagé, `fConst22 * fRecN[1] - fConst23 * fRecN[2]`, qu'un
  temporaire `fTemp` transmet aux points voisins ;
- le stencil, qui lit les états des voisins et les combine aux termes
  ci-dessus ;
- la sortie, une somme en arbre de 200 produits `fSlowM * fRecN[0]` ;
- les décalages d'état, `fRecN[2] = fRecN[1]` et `fRecN[1] = fRecN[0]`,
  soit 400 affectations.

Les cinq premières familles sont des classes larges de 200 voies, lues
directement : chaque voie lit sa propre case. Le stencil lit ses voisins et
reste déroulé.

## Les variantes

`classes.py` transforme le code de `faust -scal`. Chaque opération garde
ses opérandes et son ordre ; seul l'endroit où elle est calculée change.

| variante | ce qui passe en boucle sur les 200 voies |
| :--- | :--- |
| `scal` | rien : le code de `faust -scal` |
| `cl1` | les états deviennent des tableaux `fR0`, `fR1`, `fR2` ; les décalages deviennent deux boucles |
| `cl2` | `cl1`, plus l'entrée, le terme propre et le terme partagé |
| `cl3` | `cl2`, plus les 200 produits de la sortie (l'arbre de la somme reste déroulé) |
| `cl4` | `cl3`, plus la somme de la sortie, en boucle : l'ordre de la somme change |
| `vsig`, `vsigt`, `vsigm` | tout en boucle : le code de $V_{\mathrm{N}}$, par échantillons, par tuiles et en mode mixte |

## Commandes

Le binaire porte `Source commit: 620230f22-modified`. Il contient le
correctif commité ensuite dans `orlarey/faust-vectoriel` sous le numéro
b77aa6d. Ce correctif ne change pas le code de `-scal`.

```
faust -I libraries [-double] -scal -cn ScalDsp 2dKirchhoffThinPlate.dsp -o scal_{f,d}.h
python3 classes.py scal_f.h cl<L>_f.h Cl<L>Dsp <L>        # L = 1..4, idem en double
faust -I libraries [-double] -vsig -vsig-reg full,j,d -vsig-prim-ext [-vsig-cpp-tile 1 | -vsig-cpp-mixed] \
      -vsig-cpp vsig{,t,m}_{f,d}.h -vsig-cpp-class Vsig{,T,M}Dsp 2dKirchhoffThinPlate.dsp -o /dev/null
# vérification : double, -ffp-contract=off
c++ -O3 -march=native -std=c++17 -ffp-contract=off -I architecture -DFAUSTFLOAT=double -DHDR=<h> -DCLS=<classe> run.cpp
./run check <sortie> ; python3 cmp.py <sortie de scal> <sortie>
# temps : float, une classe par exécutable, cœur 2, 15 exécutions entrelacées
c++ -O3 -march=native -std=c++17 -I architecture -DFAUSTFLOAT=float -DHDR=<h> -DCLS=<classe> run.cpp
taskset -c 2 ./run bench
# instructions : -march=x86-64-v3 (valgrind ne sait pas exécuter l'AVX-512), N = 8192
valgrind --tool=callgrind ./run bench
```

Pour un code de $V_{\mathrm{N}}$, ajouter `-DVSIG_REAL=float` ou `double`.

- Machine : Intel Xeon 2,30 GHz, AVX-512, 4 cœurs, machine virtuelle.
- Compilateurs : `clang++` 18.1.3 et `g++` 13.3.0.
- Date : 12 décembre 2026.

`run bench` mesure le temps par échantillon, meilleur de 7 tours de 65 536
échantillons en blocs de 256. Le bouton est appuyé au début de chaque tour,
et les nombres dénormaux sont mis à zéro. `run check` calcule 48 000
échantillons. Il appuie sur le bouton à 0, puis déplace les quatre curseurs
entre les points de la grille et appuie de nouveau à 24 000.

## Vérification (`verification.tsv`)

| variante | écart maximal relatif au pic | échantillons différents sur 48 000 |
| :--- | ---: | ---: |
| `cl1`, `cl2`, `cl3` | 0 | 0 |
| `cl4` | 5,6e-17 | 7 124 |
| `vsig` | 1,8e-12 | 47 996 |

- `cl1` à `cl3` sont identiques bit pour bit au code scalaire.
- `cl4` change l'ordre de la somme de sortie.
- La comparaison détecte des fautes plantées : un poids d'entrée multiplié
  par 1,0001 donne un écart relatif de 1e-4 ; un terme partagé lu sur le
  mauvais point fait diverger la sortie.
- Les codes de $V_{\mathrm{N}}$ déclarent les curseurs dans un autre ordre
  (sortie avant entrée) : `run.cpp` les vérifie avec les valeurs permutées.

## Résultats

Temps, en ns par échantillon, médiane et minimum de 15 exécutions
(`temps.tsv`) ; instructions par échantillon de `compute`
(`instructions.tsv`) :

| variante | clang++ : médiane | min | instructions | g++ : médiane | min | instructions |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `scal` | 401 | 389 | 5 207 | 502 | 494 | 5 763 |
| `cl1` | 399 | 384 | 4 936 | 473 | 468 | 5 623 |
| `cl2` | **279** | 270 | 3 650 | 397 | 391 | 4 291 |
| `cl3` | 285 | 281 | 3 713 | **337** | 332 | 4 081 |
| `cl4` | 492 | 486 | 3 893 | 426 | 419 | 4 181 |
| `vsigt` (meilleur $V_{\mathrm{N}}$) | 588 | 574 | 6 178 | 602 | 590 | 7 127 |

Lecture :

1. **Le choix par classe bat les deux extrémités sur cette machine.**
   - Avec `clang++`, `cl2` est 1,44 fois plus rapide que le code scalaire.
   - Avec `g++`, `cl3` est 1,49 fois plus rapide.
   - Les deux sont environ deux fois plus rapides que le meilleur code de
     $V_{\mathrm{N}}$.
   - Les sorties restent identiques bit pour bit.
2. **Le gain vient des trois classes de l'entrée et des termes propre et
   partagé.** Elles représentent 600 multiplications et additions par
   échantillon, qui se vectorisent. Le nombre d'instructions baisse de 30 %.
   Ranger les états en tableaux (`cl1`) ne coûte rien et ne rapporte rien.
3. **Une réduction en boucle doit garder un arbre.** `cl4` remplace l'arbre
   de la somme de sortie par une boucle séquentielle. Sans réassociation
   (pas de `-ffast-math`), la boucle devient une chaîne de 200 additions
   dépendantes : `cl4` est plus lent que `cl3`, et même que le code
   scalaire avec `clang++`. Une classe de réduction doit garder l'arbre du
   code scalaire, ou des accumulateurs indépendants, qui changent l'ordre
   des additions.
4. **La taille du code ne baisse que de 8 à 11 %.** Le stencil déroulé
   domine. Le nombre d'instructions exécutées baisse de 30 %.

## Limites

- **La machine.** Le Xeon n'a pas la falaise mesurée sur Zen 5. La boucle
  scalaire de 5 000 instructions dépasse de toute façon son cache
  d'opérations. Le gain mesuré ici vient de la vectorisation, pas d'un
  retour sous la falaise. Il faut mesurer sur Zen 5 :
  - avec `clang++`, le code scalaire tient dans le cache d'opérations
    (245 ns) ; le gain y est inconnu ;
  - avec `g++`, il en tombe (504 ns) ; `cl3` exécute ici 4 081
    instructions par échantillon, sous le seuil d'environ 4 400 mesuré sur
    Zen 5. Ces instructions sont comptées pour x86-64-v3 : sur Zen 5, avec
    `-march=native`, le nombre sera différent.
- **Un seul programme, un choix fait à la main.** Le choix des classes
  suit la règle de la proposition (« larges et lues directement »). Il
  n'est pas le résultat d'un modèle de coût.
- **Le bruit.** Sur cette machine virtuelle, une exécution sur cinq environ
  est 1,5 fois plus lente que les autres. D'où les médianes de 15
  exécutions entrelacées.
