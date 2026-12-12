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

## Sur Zen 5

Le Xeon n'a pas la falaise du cache d'opérations : sa boucle scalaire de
5 000 instructions dépasse de toute façon son cache. La session faust-13 a
refait l'expérience sur un Zen 5 (machine rizen), où la falaise existe.

Méthode :
- en-têtes produits par `faust-vectoriel` b77aa6d (`Source commit:
  b77aa6dc6`), puis `classes.py` de ce dossier, sans modification ;
- `clang++` 21.1.8 et `g++` 15.2.0 ;
- vérification : les mêmes résultats qu'ici, avec les deux compilateurs ;
- temps : `run bench`, cœur 2, cinq copies fraîches de chaque exécutable,
  trois tours dans un ordre mélangé, soit 15 mesures par version ;
- compteurs : `perf stat`. La part du décodeur est
  x86_decoder / (op_cache + x86_decoder).

Médiane en ns par échantillon [minimum–maximum], instructions par
échantillon, part des opérations venues du décodeur :

| variante | clang++ 21 | | | g++ 15 | | |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `scal` | 245,3 [244,8–246,0] | 4 620 | 1,3 % | 488,1 [483,7–882,6] | 5 250 | 94,8 % |
| `cl1` | 251,3 [249,2–257,1] | 4 389 | 1,7 % | 250,3 [249,3–251,2] | 4 660 | 2,4 % |
| `cl2` | 222,0 [218,5–233,3] | 3 437 | 1,8 % | 217,4 [217,0–218,0] | 4 380 | 2,3 % |
| `cl3` | **220,7** [214,7–227,5] | 3 245 | 6,2 % | **203,2** [202,5–203,7] | 4 205 | 1,3 % |
| `cl4` | 343,9 [342,2–356,2] | 3 603 | 1,7 % | 290,0 [289,6–414,9] | 4 164 | 42,1 % |

Lecture :

1. **Avec `clang++`, le code scalaire tient dans le cache et `cl3` gagne
   10 %.** Le gain est petit mais réel : au pire, `cl3` met 227,5 ns, et
   au mieux, `scal` en met 244,8.
2. **Avec `g++`, le code scalaire est tombé de la falaise et `cl3` le rend
   2,4 fois plus rapide.** Le code scalaire reçoit 95 % de ses opérations
   du décodeur. `cl1` suffit déjà à repasser sous la falaise (250 ns, 2,4 %
   de décodeur) : il ne fait que mettre les décalages d'état en boucle.
   `cl3` est plus rapide que le meilleur code de `clang++`.
3. **Le budget porte sur la taille statique de la boucle, pas sur les
   instructions exécutées.** `cl1` exécute 4 660 instructions par
   échantillon avec `g++`, au-dessus du seuil d'environ 4 400, et tient
   pourtant dans le cache. Une boucle sur les voies occupe moins de place
   qu'elle n'exécute d'instructions.
4. **La réduction en boucle séquentielle (`cl4`) est la plus lente des
   variantes 2 à 4**, avec les deux compilateurs.
5. Selon les critères de lecture de la proposition, c'est le premier cas :
   **le choix par classe bat les deux extrémités, avec les deux
   compilateurs, sur les deux machines.**

## Limites
- **Un seul programme, un choix fait à la main.** Le choix des classes
  suit la règle de la proposition (« larges et lues directement »). Il
  n'est pas le résultat d'un modèle de coût.
- **Le bruit.** Sur cette machine virtuelle, une exécution sur cinq environ
  est 1,5 fois plus lente que les autres. D'où les médianes de 15
  exécutions entrelacées.
