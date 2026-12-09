---
title: Du langage des signaux au langage des vecteurs de signaux
subtitle: Formalisation idéalisée — version 2, 8 décembre 2026
date: 8 décembre 2026
document-style: note-a4
language: fr
---

# Évolutions depuis la version précédente

Cette version explicite la réindexation $V[π]$, qui permet de sélectionner,
de permuter et de dupliquer les composantes d'un vecteur. La version 1 ne la
présentait que par un tableau de cinq lignes. Elle illustre aussi les
traductions entre le scalaire et le vectoriel par des diagrammes commutatifs.

Cette section résume les changements : elle emploie des notations qui ne sont
définies que plus loin. L'index des notations, en fin de document, indique
pour chacune la section qui la définit.

**Ajouts**

- Une sous-section « La réindexation π : projections, sélections,
  duplications », dans la section consacrée au langage des vecteurs de
  signaux. Elle contient :
  - la définition de la réindexation, qui explicite la notation
    $π : [m] → [n]$ : $[n]$ est l'ensemble des positions d'un vecteur de
    largeur $n$, $n$ est la largeur de la source $V$, $m$ celle du résultat
    $V[π]$, et π associe à chaque position du résultat la position de la
    source où elle est lue. Un exemple tabulé, la raison pour laquelle la
    flèche va du résultat vers la source, et le sens inverse de $κ : [n] → [m]$
    pour la réduction ;
  - la définition de π par la simple liste des positions lues dans la
    source, dans l'ordre des positions du résultat : sa longueur est $m$ et
    ses valeurs sont des positions entre 1 et $n$ ;
  - la classification des réindexations : projection, sélection,
    permutation, diffusion, duplication ;
  - la factorisation de toute réindexation en une sélection suivie d'une
    duplication ;
  - la composition des réindexations, avec un exemple calculé ;
  - un tableau d'exemples concrets sur un vecteur de quatre signaux,
    dont une transposition ;
  - la correspondance avec le routage de Faust : `_`, `!`, `,`, `<:` et
    `route`. La primitive `route` s'exprime par une réindexation suivie d'une
    réduction, ce qui illustre la dualité entre π et κ ;
  - la mise au point « `route` est strictement plus général que la
    réindexation » : un tableau des trois sortes de sorties selon les fibres
    de κ (une entrée, une somme, la constante 0), et la formulation de `route`
    comme produit par une matrice à coefficients entiers naturels, où la
    réindexation, la sélection et la permutation sont des cas particuliers.
- Deux compléments sur la réindexation, placés après les notions qu'ils
  utilisent : son comportement vis-à-vis de l'aplatissement, des opérations
  et des feuilles (fin de la section « Lois structurelles ») ; les endroits
  où la vectorisation produit des réindexations (fin de la section
  « Vectorisation »).
- Des diagrammes commutatifs pour les traductions : correction de
  l'aplatissement, plongement comme section de l'aplatissement, naturalité de
  φ vis-à-vis de la réindexation et de la réduction, chaîne des formes et
  critère de validation.
- Une section « Lecture catégorique », après les lois structurelles : la réindexation agit de façon
  contravariante, la réduction de façon covariante, et l'aplatissement φ est
  une transformation naturelle (exactement pour π, modulo AC pour κ). C'est la
  forme précise de la dualité entre π et κ.
- Un index des notations, en fin de document.

**Modifications**

- **Notation.** 𝕊 désigne désormais les seuls *termes* scalaires, et
  $𝒟 = ℤ → ℝ$ les signaux vus comme fonctions du temps : $⟦S⟧ ∈ 𝒟$ et
  $⟦V⟧ ∈ 𝒟^n$. $𝕍_n$ désigne les termes vectoriels de largeur $n$. Les
  versions précédentes, comme `signaux.md`, notaient 𝕊 aussi bien les termes
  que leurs dénotations ; les diagrammes ont besoin de les distinguer.
- Les sous-sections « Plongement » et « Aplatissement » portent les
  signatures précises $ι : 𝕊 → 𝕍_1$ et $φ : 𝕍_n → 𝕊^n$.

- Dans la sous-section « Syntaxe » du langage des vecteurs de signaux, le
  tableau des opérations de routage est remplacé par un renvoi à la nouvelle
  sous-section.
- **Toute notation est définie avant son emploi.** Une relecture systématique
  a ajouté les définitions manquantes :
  - la tête $\mathsf{hd}(s)$ d'un nœud, ses arguments $\mathsf{arg}_p(s)$,
    les données $k(s)$, $c(s)$, $i(s)$ des feuilles, la classe $D(u)$ d'un
    nœud, la hauteur et $σ_∞$ ;
  - la largeur $|V|$, la composante $⟦V⟧_j$, l'écriture $(k_1, …, k_n)$ et
    $\vec 1$ des vecteurs de constantes, la notation $(a, b, c, d)$ des
    exemples ;
  - le DAG et le partage, la normalisation norm, la réunion ⊎ de
    multi-ensembles, l'équivalence sémantique ≡, l'égalité $=_{\mathrm{AC}}$,
    la notation $λt.\,E$, la combinaison $\hat{\bigoplus}_{j ∈ J}$, l'ensemble
    $𝕊^n$ des $n$-uplets, l'ensemble ℰ des arcs ;
  - les mots « voie » et « signature majoritaire », et la flèche → d'une loi
    orientée ;
  - les flèches verticales des carrés de naturalité, étiquetées φ.
  - les noms et lettres des exemples : constantes $a_i$, $b_i$, primitive
    unaire $f$, sigle SIMD, passe `revealMatrix`, option `-fam`.
- **Symboles qui désignaient deux choses.** Ils ont été renommés :
  - 𝒮 désigne les nœuds du DAG, et 𝒩 seulement les tuples en forme normale ;
  - θ et δ désignent la sélection et la duplication d'une factorisation, et ι
    seulement le plongement ;
  - $X^{\flat}$ désigne le symbole scalaire associé à $X$, et le chapeau seulement
    l'interprétation d'une primitive ($\hat⋆$) ;
  - les membres d'une classe s'écrivent $s_j$ au lieu de $c_j$, et les gains
    de l'exemple 1 $g_i$ au lieu de $c_i$, car $c$ désigne une entrée ;
  - les dimensions d'une matrice transposée s'écrivent $n_1 × n_2$, et ses
    éléments $v_1, …, v_6$, car $r$, $s$, $c$ et $e$ ont déjà un sens ;
  - $|𝒮|$ et $|ℰ|$ comptent les nœuds et les arcs, au lieu de $N$ et $E$, car
    $N$ marque la forme normale ;
  - les règles de régularisation s'écrivent $(\mathrm{Reg}_…)$ au lieu de
    $(N_…)$, pour la même raison, et la règle d'unification des opérandes
    (Opérandes) au lieu de (AC), qui désigne l'égalité modulo AC ;
  - la concaténation des tuples sémantiques s'écrit ‖ au lieu de ·, qui
    désigne le produit ;
  - la seconde réindexation de la loi $(L_2)$ s'écrit τ au lieu de σ, réservé
    aux signatures ;
  - la matrice d'un `route` s'écrit $R$ au lieu de $M$, réservé aux
    multi-ensembles ;
  - l'application de la loi $(L_{10})$ s'écrit $[κ_A, κ_B]$ au lieu de
    $κ_A + κ_B$, qui n'est pas une somme ;
  - les enfants ordonnés s'écrivent $u_1, …, u_a$ au lieu de $t_1, …, t_a$,
    car $t$ est le temps ; la fonction $λt.\,E$ au lieu de $λt.\,e$, car $e$
    désigne un élément neutre ;
  - les classes des exemples s'écrivent $C_g$, $C_{\mathtt{I}}$, $C_a$, $C_b$
    au lieu de $K$, $J$, $A$, $B$ ;
  - les indices des formes s'écrivent en romain, $S_{\mathrm{N}}$, $V_{\mathrm{N}}$,
    $V_{\mathrm{C}}$, $𝕍^{\mathrm{N}}$, $φ^{\mathrm{C}}$…, car ce sont des
    étiquettes (« normale », « calcul ») et non des variables ;
  - les applications $V ↦ V[π]$ et $V ↦ \mathsf{red}_⊕[κ](V)$ s'écrivent
    $(·)[π]$ et $\mathsf{red}_⊕[κ]$, au lieu de $r_π$ et $r_κ$ ;
  - les sorties de `route` s'écrivent avec les composantes $(a, b, c)$, au
    lieu de $V_1$, $V_2$, $V_3$, qui désignent des termes.
- **Renvois en avant.** Les passages qui utilisaient une notion définie plus
  loin ont été déplacés après elle (voir les compléments ci-dessus et la
  « Lecture catégorique »), ou portent un renvoi explicite à la section qui
  la définit.

**Terminologie**

- Le nom « réindexation » est conservé pour $V[π]$. Le mot « projection »
  désigne son cas particulier $π = (i)$, qui extrait une seule composante ;
  la projection $X_i$ d'un groupe récursif en est un exemple, puisqu'elle
  s'écrit $X[(i)]$.

# Objet

Cette note pose une base formelle commune pour étudier le passage du langage des
signaux de Faust à un langage de *vecteurs de signaux*. Elle décrit :

1. le langage des signaux actuel, sous une forme idéalisée réduite à quatre
   constructions : constantes, entrées, primitives abstraites, retard, plus les
   groupes récursifs ;
2. un langage de vecteurs de signaux construit sur le même noyau ;
3. la contrainte d'**uniformité des opérations** : il n'y a pas de vecteurs
   d'opérations, un nœud vectoriel applique *une seule* primitive à toutes ses
   composantes ;
4. les deux traductions qui relient les deux langages : le plongement
   (scalaire → vecteur) et l'aplatissement (vecteur → scalaire) ;
5. les lois structurelles qui identifient deux termes vectoriels de même
   aplatissement ;
6. la chaîne des formes : forme normale scalaire, forme normale vectorielle,
   forme de calcul vectorielle ;
7. l'algorithme de vectorisation, qui passe de la forme normale scalaire à la
   forme normale vectorielle, et la forme de calcul vectorielle.

Les notations suivent `ondemand-expressivee/signaux.md`, avec une précision :
on distingue les termes de leurs dénotations.

- 𝕊 est l'ensemble des **termes** de signaux (la syntaxe scalaire) ;
- $𝒟 = ℤ → ℝ$ est l'ensemble des **signaux** vus comme fonctions du temps ;
- ⟦·⟧ est la sémantique : $⟦S⟧ ∈ 𝒟$ pour un terme $S ∈ 𝕊$ ;
- $𝕍_n$ est l'ensemble des termes vectoriels de largeur $n$, et 𝕍 leur
  réunion ;
- $\mathsf{def}⟦X⟧$ est la définition d'un groupe récursif, $\mathtt{I}_c$
  l'entrée $c$.

Les horloges (↓, ↑), les éléments d'interface, les tables, les fonctions
étrangères et les sons sont laissés de côté.

# Le langage des signaux idéalisé

## Syntaxe

On se donne un ensemble 𝒫 de primitives numériques. Chaque $⋆ ∈ 𝒫$ a une arité
$a(⋆) ∈ ℕ$ et une interprétation $\hat⋆ : ℝ^{a(⋆)} → ℝ$. On se donne aussi un
ensemble 𝒳 de symboles récursifs.

Parmi les primitives binaires, on distingue un sous-ensemble 𝒜 ⊆ 𝒫 de
primitives **associatives et commutatives** munies d'un élément neutre $e_⊕$ :
l'addition ($e_+ = 0$) et la multiplication ($e_× = 1$). La forme normale
(celle que calcule le compilateur, voir « La chaîne des formes ») écrit leurs applications répétées comme des nœuds n-aires $⊕\{S_1, …, S_k\}$,
dont les opérandes forment un multi-ensemble rangé dans un ordre canonique
(`sigSum`, `sigProd`).

Les signaux sont engendrés par la grammaire suivante.

```adt
S ::= k                  (* constante, k ∈ ℝ *)
    | I(c)               (* entrée audio numéro c ∈ ℕ *)
    | ⋆(S, …, S)         (* application d'une primitive ⋆ ∈ 𝒫, d'arité a(⋆) *)
    | S @ S              (* S₁ retardé de S₂ échantillons *)
    | X(i)               (* i-ème composante du groupe récursif X ∈ 𝒳 *)
    | ⊕{S, …, S}         (* nœud n-aire d'une primitive ⊕ ∈ 𝒜 *)
```

Dans la suite, on écrit $\mathtt{I}_c$ pour `I(c)` et $X_i$ pour `X(i)`. On
identifie $⊕(S_1, S_2)$ et $⊕\{S_1, S_2\}$, et plus généralement deux termes
égaux modulo l'associativité et la commutativité de ⊕ (égalité « modulo AC »,
notée $S =_{\mathrm{AC}} S'$).

Pour un multi-ensemble $M$ de signaux, on note $\widetilde{⊕}\,M$ le terme
$e_⊕$ si $M = ∅$, le terme $S$ si $M = \{S\}$, et $⊕\{M\}$ sinon.

À chaque symbole $X ∈ 𝒳$ est associée une définition, qui est un **tuple** de
signaux :

$$\mathsf{def}⟦X⟧ = (S_1, …, S_n) ∈ 𝕊^n, \qquad |X| \overset{\text{déf}}{=} n,$$

où $𝕊^n$ est l'ensemble des $n$-uplets de termes scalaires.

Un **programme** est un couple $(\mathsf{def}, (S_1, …, S_m))$ : un environnement
de définitions récursives et le tuple des $m$ sorties.

::: definition [Bonne formation]
- $⋆(S_1, …, S_a)$ exige $a = a(⋆)$.
- $X_i$ exige $1 ≤ i ≤ |X|$.
- $⊕\{S_1, …, S_k\}$ exige $k ≥ 2$.
- **Causalité.** Toute dépendance d'un $X_i$ envers un symbole de son propre
  cycle passe sous un retard strictement positif. Dans Faust, c'est le retard
  de 1 introduit par `~`. On suppose cette condition remplie et on ne la
  discute pas ici.
:::

## Sémantique

Les entrées sont données par des signaux $x_c ∈ 𝒟$, nuls pour $t < 0$. Un
terme $S ∈ 𝕊$ désigne un signal $⟦S⟧ ∈ 𝒟$, c'est-à-dire une fonction du temps
$⟦S⟧ : ℤ → ℝ$. On a $⟦S⟧(t) = 0$ pour
$t < 0$, et pour $t ≥ 0$ :

```math
\begin{aligned}
⟦k⟧(t) &= k\\
⟦\mathtt{I}_c⟧(t) &= x_c(t)\\
⟦⋆(S_1, …, S_a)⟧(t) &= \hat⋆\big(⟦S_1⟧(t), …, ⟦S_a⟧(t)\big)\\
⟦S_1 @ S_2⟧(t) &= ⟦S_1⟧\big(t − ⟦S_2⟧(t)\big)\\
⟦X_i⟧(t) &= ⟦S_i⟧(t) \quad \text{avec } \mathsf{def}⟦X⟧ = (S_1, …, S_n)\\
⟦⊕\{S_1, …, S_k\}⟧(t) &= ⟦S_1⟧(t) \mathbin{\hat⊕} ⋯ \mathbin{\hat⊕} ⟦S_k⟧(t)
\end{aligned}
```

La condition de causalité garantit que ce système d'équations définit les
$⟦X_i⟧$ de façon unique, par récurrence sur $t$.

## Le tuple est déjà là, mais seulement en deux endroits

Le langage est *scalaire* : chaque terme désigne un signal. Le tuple $𝕊^n$
n'apparaît qu'à deux endroits, **hors** de la grammaire des termes :

- les définitions $\mathsf{def}⟦X⟧$ des groupes récursifs ;
- le tuple des sorties du programme.

Dans les deux cas, on n'y accède que par projection : $X_i$ pour les groupes, et
implicitement par le numéro de sortie pour le programme. Le langage des vecteurs
de signaux fait du tuple une construction *de la grammaire elle-même*.

# Le langage des vecteurs de signaux

## Syntaxe

Un terme vectoriel $V$ désigne un $n$-uplet de signaux $⟦V⟧ ∈ 𝒟^n$, dont on
note $⟦V⟧_j$ la $j$-ème composante ; la sous-section « Sémantique » en donne
la définition. Sa **largeur** $n ∈ ℕ$ est connue statiquement ; on la note
$|V|$, et l'on note $𝕍_n$ l'ensemble des termes de largeur $n$. Ses composantes sont repérées par leur **position**
$1, 2, …, n$, et l'on note $[n] = \{1, …, n\}$ l'ensemble de ces positions.
Quand on considère un calcul mené composante par composante, on appelle aussi
**voie** chacune de ces positions, avec le calcul qui s'y fait.

```adt
V ::= K(k₁, …, kₙ)       (* vecteur de constantes, kⱼ réels *)
    | I(c₁, …, cₙ)       (* vecteur d'entrées, cⱼ entiers *)
    | ⋆(V, …, V)         (* une même primitive ⋆, composante par composante *)
    | V @ V              (* retard, composante par composante *)
    | X                  (* groupe récursif, vu comme un vecteur *)
    | ε                  (* vecteur vide *)
    | V ‖ V              (* concaténation *)
    | V[π]               (* réindexation, π : [m] → [n] *)
    | red⊕[κ](V)         (* réduction par ⊕ ∈ 𝒜, κ : [n] → [m] *)
```

Dans la suite, on écrit $\vec k$ pour `K(k₁, …, kₙ)` et $\mathtt{I}[\vec c]$
pour `I(c₁, …, cₙ)`. On écrit aussi $(k_1, …, k_n)$ pour $\vec k$, et
$\vec 1$ pour $(1, …, 1)$. Dans les exemples, $V = (a, b, c, d)$ désigne un
vecteur de largeur 4 dont les composantes sont les signaux $a$, $b$, $c$ et
$d$. Dans $V[π]$ et $\mathsf{red}_⊕[κ](V)$, $n$ est la largeur
de $V$ et $m$ celle du résultat.

Une définition récursive est maintenant un **terme vectoriel** et non plus un
tuple de termes : $\mathsf{def}⟦X⟧ = V$. Un programme est un couple
$(\mathsf{def}, V_{\text{out}})$, où $V_{\text{out}}$ est un seul terme, de
largeur $m$.

La réindexation $V[π]$ couvre à elle seule toutes les opérations de routage :
projection, sélection, permutation, diffusion et duplication. Elle est
détaillée dans la sous-section suivante.

La réduction $\mathsf{red}_⊕[κ](V)$ est l'opération duale de la réindexation.
$V[π]$ *lit* : la composante $j$ du résultat est la composante $π(j)$ de $V$.
$\mathsf{red}_⊕[κ](V)$ *accumule* : la composante $i$ du résultat combine par ⊕
toutes les composantes $j$ de $V$ telles que $κ(j) = i$, c'est-à-dire la
**fibre** $κ^{-1}(i)$. Une fibre vide donne $e_⊕$. Les flèches de π et de κ
vont en sens contraires ; la sous-section suivante explique pourquoi. La réduction totale d'un
vecteur s'écrit avec $κ = (1, …, 1)$ ; la fusion `:>` de $r$ blocs de largeur
$m$ s'écrit avec $κ(j) = ((j − 1) \bmod m) + 1$.

## La réindexation π : projections, sélections, duplications

### Définition

**Positions.** Un vecteur de largeur $n$ a $n$ composantes, repérées par leur
position $1, 2, …, n$. On note $[n] = \{1, …, n\}$ l'ensemble de ces
positions. Par exemple, $V = (a, b, c, d)$ est de largeur 4, l'ensemble de ses
positions est $[4] = \{1, 2, 3, 4\}$, $a$ est en position 1 et $d$ en
position 4.

**Les deux largeurs.** Une réindexation transforme un vecteur $V$, la
**source**, en un vecteur $V[π]$, le **résultat**. Deux largeurs
interviennent :

- $n$ est la largeur de la source $V$ ;
- $m$ est la largeur du résultat $V[π]$.

Elles sont indépendantes l'une de l'autre : $m$ est plus petit que $n$ pour
une sélection stricte, égal pour une permutation, et peut être plus grand pour
une duplication.

**L'application π.** Pour chaque position $j$ du résultat, $π(j)$ est la
position de la source où l'on **lit** la composante $j$. L'application π va
donc des positions du résultat vers celles de la source :

$$π : [m] → [n], \qquad ⟦V[π]⟧_j = ⟦V⟧_{π(j)}.$$

La notation $π : [m] → [n]$ se lit ainsi : π est une **fonction** qui associe
à chacune des $m$ positions du résultat une position parmi les $n$ positions
de la source. L'ensemble de départ $[m]$ fixe la largeur du résultat ;
l'ensemble d'arrivée $[n]$ doit être celui des positions de $V$, ce qu'exige
la règle (W-Idx) de la sous-section « Largeurs ».

**Notation par tuple.** Comme les positions du résultat sont simplement
$1, 2, …, m$, il suffit, pour définir π, de donner la **liste des positions
lues dans la source**, dans l'ordre des positions du résultat :
$π = (π(1), …, π(m))$. La première valeur de la liste est la position lue pour
la composante 1 du résultat, la deuxième pour la composante 2, et ainsi de
suite. La **longueur** de la liste est donc la largeur $m$ du résultat ;
chacune de ses **valeurs** est une position de la source, entre 1 et $n$.
Toute liste de cette forme définit une réindexation, et réciproquement. Par exemple, avec $V = (a, b, c, d)$ et $π = (4, 1, 4)$, on a $n = 4$
et $m = 3$ :

| position $j$ du résultat | position $π(j)$ lue dans $V$ | composante obtenue |
| :--- | :--- | :--- |
| 1 | 4 | $d$ |
| 2 | 1 | $a$ |
| 3 | 4 | $d$ |

Donc $V[π] = (d, a, d)$. Les positions 2 et 3 de $V$ ne sont pas lues : $b$ et
$c$ sont ignorés. La position 4 est lue deux fois : $d$ est dupliqué.

**Pourquoi la flèche va du résultat vers la source.** Les signaux circulent de
$V$ vers $V[π]$, mais π va dans l'autre sens. C'est ce sens qui fait de π une
*application* : à chaque position du résultat correspond exactement une
position de la source, de sorte que chaque composante du résultat est bien
définie. Dans l'autre sens, ce ne serait pas une application, car une
position de la source peut être lue zéro fois (elle est ignorée) ou plusieurs
fois (elle est dupliquée). Toute application $[m] → [n]$ convient, sans autre
condition.

**Le cas de la réduction, en sens inverse.** Pour $\mathsf{red}_⊕[κ](V)$, avec
$V$ de largeur $n$ et un résultat de largeur $m$, l'application va de la
source vers le résultat : $κ : [n] → [m]$. Chaque position $j$ de la source
est **envoyée** vers une seule position $κ(j)$ du résultat, où elle est
accumulée par ⊕. C'est maintenant une position du résultat qui peut recevoir
zéro composante (elle vaut $e_⊕$) ou plusieurs (elle vaut leur combinaison).
Par exemple, avec $V = (a, b, c)$ et $κ = (2, 1, 2)$, on a $n = 3$, $m = 2$ et
$\mathsf{red}_+[κ](V) = (b,\; a + c)$. Le sens des flèches exprime la dualité :
π lit, chaque position du résultat lisant une seule source ; κ accumule,
chaque position de la source allant vers une seule destination.

Une réindexation ne **calcule** rien : elle se contente de brancher des fils.
Chaque composante du résultat est un signal déjà présent dans $V$, pris tel
quel. C'est pourquoi la contrainte d'uniformité ne la concerne pas : elle ne
porte aucune opération, seulement du routage.

### Classification

Les propriétés de π donnent les cas usuels :

| propriété de π | nom | effet | largeur |
| :--- | :--- | :--- | :--- |
| $m = 1$, $π = (i)$ | projection | extrait la composante $i$ | 1 |
| injective | sélection | garde certaines composantes, chacune une fois, dans un ordre quelconque | $m ≤ n$ |
| bijective | permutation | réordonne toutes les composantes | $m = n$ |
| constante, $π = (i, …, i)$ | diffusion | recopie la composante $i$ sur $m$ voies | $m$ |
| non injective | duplication | au moins une composante est utilisée plusieurs fois | $m$ quelconque |
| $m = 0$, $π = ()$ | sélection vide | ne garde rien : le résultat est ε | 0 |

Une composante de $V$ que π n'atteint pas est simplement **ignorée**. Une
composante atteinte plusieurs fois est lue plusieurs fois, sans être
recalculée : toutes ses copies désignent le même signal.

::: proposition [Sélection, puis duplication]
Toute réindexation se factorise en une sélection suivie d'une duplication
surjective. Soit $\{i_1 < ⋯ < i_k\}$ l'image de π. Posons
$θ = (i_1, …, i_k)$, injective, et $δ : [m] → [k]$, surjective, avec
$δ(j) = q$ si $π(j) = i_q$. Alors $π = θ ∘ δ$, et par la règle de
composition (sous-section « Composition » ci-dessous) :

$$V[π] = V[θ][δ].$$
:::

On garde d'abord les composantes utiles, puis on les distribue. Par exemple,
$π = (3, 1, 3, 3)$ sur une largeur 4 donne $θ = (1, 3)$, qui sélectionne les
composantes 1 et 3, puis $δ = (2, 1, 2, 2)$, qui les distribue.

### Composition

Réindexer deux fois revient à réindexer une fois, par la composée prise dans
l'ordre inverse : pour $π : [m] → [n]$ et $τ : [l] → [m]$,
$V[π][τ] = V[π ∘ τ]$. C'est la loi $(L_2)$ de la section « Lois
structurelles ». La composante $j$ de
$V[π][τ]$ est la composante $τ(j)$ de $V[π]$, c'est-à-dire la composante
$π(τ(j))$ de $V$.

Avec $π = (3, 1, 2)$ et $τ = (2, 2, 1)$ :

$$π ∘ τ = \big(π(2), π(2), π(1)\big) = (1, 1, 3).$$

Pour $V = (a, b, c)$, on a bien $V[π] = (c, a, b)$, puis
$(c, a, b)[τ] = (a, a, c) = V[(1, 1, 3)]$.

### Exemples sur un vecteur de quatre signaux

Soit $V = (a, b, c, d)$, où $a$, $b$, $c$ et $d$ sont quatre signaux
quelconques.

| π | $V[π]$ | nature |
| :--- | :--- | :--- |
| $(2)$ | $(b)$ | projection de la composante 2 |
| $(2, 3)$ | $(b, c)$ | sélection d'un bloc contigu |
| $(1, 3)$ | $(a, c)$ | sélection des composantes de rang impair |
| $(4, 3, 2, 1)$ | $(d, c, b, a)$ | permutation : inversion |
| $(2, 1, 4, 3)$ | $(b, a, d, c)$ | permutation : échange deux à deux |
| $(1, 3, 2, 4)$ | $(a, c, b, d)$ | permutation : transposition d'une matrice 2 × 2 rangée par lignes |
| $(1, 1, 1)$ | $(a, a, a)$ | diffusion de $a$ sur trois voies |
| $(1, 2, 3, 4, 1, 2, 3, 4)$ | $(a, b, c, d, a, b, c, d)$ | duplication du vecteur entier |
| $(1, 1, 2, 2, 3, 3, 4, 4)$ | $(a, a, b, b, c, c, d, d)$ | duplication de chaque composante |
| $(4, 1, 4)$ | $(d, a, d)$ | sélection et duplication mêlées |
| $()$ | ε | sélection vide |

**Transposition.** Plus généralement, un vecteur de largeur $n_1 · n_2$ peut se
lire comme une matrice de $n_1$ lignes et $n_2$ colonnes, rangée ligne par ligne.
Sa transposée, rangée elle aussi ligne par ligne, est la réindexation

$$π\big((q − 1)\, n_1 + p\big) = (p − 1)\, n_2 + q, \qquad p ∈ [n_1],\; q ∈ [n_2].$$

Pour $n_1 = 2$, $n_2 = 3$ et $V = (v_1, …, v_6)$, dont les lignes sont
$(v_1, v_2, v_3)$ et $(v_4, v_5, v_6)$, on obtient $π = (1, 4, 2, 5, 3, 6)$ et
$V[π] = (v_1, v_4, v_2, v_5, v_3, v_6)$. C'est un **entrelacement** des deux lignes.

### Correspondance avec le routage de Faust

Les constructions de routage des diagrammes de Faust sont des réindexations,
appliquées au vecteur des signaux qui entrent dans la construction.

| expression Faust | entrées | réindexation |
| :--- | :--- | :--- |
| `_` | 1 | $(1)$ : identité |
| `!` | 1 | $()$ : sélection vide |
| `_,!` | 2 | $(1)$ : projection de la première entrée |
| `!,_,_` | 3 | $(2, 3)$ : sélection |
| `_ <: _,_,_` | 1 | $(1, 1, 1)$ : diffusion |
| `_,_ <: _,_,_,_` | 2 | $(1, 2, 1, 2)$ : duplication du vecteur |
| `route(4,4,(1,4),(2,3),(3,2),(4,1))` | 4 | $(4, 3, 2, 1)$ : inversion |

En général, `A <: B`, où $A$ a $n$ sorties et $B$ a $k · n$ entrées, applique
la réindexation $π(j) = ((j − 1) \bmod n) + 1$ aux sorties de $A$.

**La primitive `route` illustre la dualité entre π et κ.** L'expression
`route(n,m,(s₁,d₁),…,(sᵣ,dᵣ))` relie l'entrée $s_l$ à la sortie $d_l$. Une
sortie qui ne reçoit rien vaut 0, et les entrées qui arrivent sur une même
sortie s'**additionnent** : c'est ce que fait la propagation de `route` dans
le compilateur. Elle s'écrit donc exactement

$$\mathsf{route} = \mathsf{red}_+[κ]\big(V[π]\big), \qquad π = (s_1, …, s_r), \quad κ = (d_1, …, d_r).$$

La réindexation π lit les sources, et la réduction κ accumule sur les
destinations ; une fibre vide de κ donne bien $e_+ = 0$. Par exemple,
`route(3,2,(1,2),(2,1),(3,2))` donne $π = (1, 2, 3)$ et $κ = (2, 1, 2)$,
donc, pour $V = (a, b, c)$, les sorties $(b,\; a + c)$. Quand κ est bijective, il n'y a ni
somme ni zéro, et `route` se réduit à la réindexation $V[π ∘ κ^{-1}]$ :
l'inversion du tableau précédent est le cas $π = \mathrm{id}$,
$κ = (4, 3, 2, 1)$.

**`route` est strictement plus général que la réindexation.** Toute
réindexation est un `route` : $V[π]$ est le `route` de paires $(π(j), j)$,
c'est-à-dire le cas $κ = \mathrm{id}$, où chaque sortie reçoit exactement une
entrée. La réciproque est fausse. Selon sa fibre $κ^{-1}(i)$, une sortie $i$
de `route` est de l'une des trois sortes suivantes.

| fibre $κ^{-1}(i)$ | sortie $i$ | exprimable par une réindexation seule ? |
| :--- | :--- | :--- |
| un seul élément | une entrée, telle quelle | oui |
| plusieurs éléments | une **somme** d'entrées | non : il faut une addition |
| vide | la constante **0** | non : 0 n'est pas une composante de $V$ |

Un `route` est donc une réindexation exactement quand toutes ses fibres ont
un seul élément, c'est-à-dire quand κ est bijective. Les additions qu'il
contient sont de vrais calculs, mais elles restent compatibles avec la
contrainte d'uniformité : ce sont toutes la même opération, réunie en un seul
nœud $\mathsf{red}_+$. La fusion `:>` est un cas particulier de `route`.

**Formulation matricielle.** Un `route` à $n$ entrées et $m$ sorties calcule
$R · V$, où $R$ est une matrice $m × n$ à coefficients entiers naturels :

$$R_{ij} = \big|\{\, l \mid s_l = j \text{ et } d_l = i \,\}\big|,$$

le nombre de paires qui relient l'entrée $j$ à la sortie $i$. Dans cette
lecture :

- une **réindexation** est une matrice dont chaque ligne contient exactement
  un 1, les autres coefficients étant nuls ;
- une **sélection** est une réindexation dont chaque colonne contient au
  plus un 1 ;
- une **permutation** est une matrice de permutation ;
- la **composition** de deux `route` correspond au produit de leurs matrices,
  et donne donc encore un `route`.

Pour `route(3,2,(1,2),(2,1),(3,2))`, la matrice est

$$R = \begin{pmatrix} 0 & 1 & 0 \\ 1 & 0 & 1 \end{pmatrix},$$

dont la deuxième ligne contient deux 1 : c'est la somme $a + c$ des composantes 1 et 3, qu'aucune
réindexation ne peut produire.

## Largeurs

Le jugement $⊢ V : n$ attribue sa largeur à un terme. On se donne une largeur
déclarée $|X|$ pour chaque symbole récursif.

```math
\begin{array}{c@{\qquad\qquad}c}
\dfrac{\vec k ∈ ℝ^n}{⊢ \vec k : n}\;\textsf{(W-Const)}
&
\dfrac{\vec c ∈ ℕ^n}{⊢ \mathtt{I}[\vec c] : n}\;\textsf{(W-In)}
\\[3ex]
\dfrac{⊢ V_1 : n \quad ⋯ \quad ⊢ V_{a(⋆)} : n}{⊢ ⋆(V_1, …, V_{a(⋆)}) : n}\;\textsf{(W-Prim)}
&
\dfrac{⊢ V_1 : n \quad ⊢ V_2 : n}{⊢ V_1 @ V_2 : n}\;\textsf{(W-Delay)}
\\[3ex]
\dfrac{}{⊢ X : |X|}\;\textsf{(W-Rec)}
&
\dfrac{}{⊢ ε : 0}\;\textsf{(W-Empty)}
\\[3ex]
\dfrac{⊢ V_1 : n_1 \quad ⊢ V_2 : n_2}{⊢ V_1 ‖ V_2 : n_1 + n_2}\;\textsf{(W-Cat)}
&
\dfrac{⊢ V : n \quad π : [m] → [n]}{⊢ V[π] : m}\;\textsf{(W-Idx)}
\\[3ex]
\dfrac{⊢ V : n \quad κ : [n] → [m] \quad ⊕ ∈ 𝒜}{⊢ \mathsf{red}_⊕[κ](V) : m}\;\textsf{(W-Red)}
&
\end{array}
```

Une définition est bien formée si $⊢ \mathsf{def}⟦X⟧ : |X|$.

La règle (W-Prim) exige que tous les arguments aient la **même** largeur. Il n'y
a pas de diffusion implicite : la diffusion passe par une réindexation
explicite.

## Sémantique

Un terme de largeur $n$ désigne un $n$-uplet de signaux, $⟦V⟧ ∈ 𝒟^n$, de
composantes $⟦V⟧_j$. On note encore ‖ la concaténation des tuples, et
$λt.\, E$ la fonction $t ↦ E$. Pour ⊕ ∈ 𝒜 et des réels $x_j$, $j ∈ J$,
$\hat{\bigoplus}_{j ∈ J}\, x_j$ est leur combinaison par $\hat⊕$, qui vaut
$e_⊕$ si $J = ∅$ ; l'ordre est indifférent, puisque ⊕ est associative et
commutative.

```math
\begin{aligned}
⟦\vec k⟧_j &= ⟦k_j⟧\\
⟦\mathtt{I}[\vec c]⟧_j &= ⟦\mathtt{I}_{c_j}⟧\\
⟦⋆(V_1, …, V_a)⟧_j &= λt.\; \hat⋆\big(⟦V_1⟧_j(t), …, ⟦V_a⟧_j(t)\big)\\
⟦V_1 @ V_2⟧_j &= λt.\; ⟦V_1⟧_j\big(t − ⟦V_2⟧_j(t)\big)\\
⟦X⟧ &= ⟦\mathsf{def}⟦X⟧⟧\\
⟦ε⟧ &= ()\\
⟦V_1 ‖ V_2⟧ &= ⟦V_1⟧ ‖ ⟦V_2⟧\\
⟦V[π]⟧_j &= ⟦V⟧_{π(j)}\\
⟦\mathsf{red}_⊕[κ](V)⟧_i &= λt.\; \textstyle\hat{\bigoplus}_{j ∈ κ^{-1}(i)} ⟦V⟧_j(t)
\end{aligned}
```

Comme pour le langage scalaire, chaque composante vaut 0 pour $t < 0$, et
l'équation de $X$ s'entend par récurrence sur $t$ sous la condition de
causalité.

# Uniformité : il n'y a pas de vecteurs d'opérations

## Énoncé

Dans $⋆(V_1, …, V_a)$, la primitive ⋆ ne dépend pas de l'indice $j$ de la
composante. Il en va de même pour @. Un nœud vectoriel est donc l'image, *par
une seule opération*, de $n$ calculs scalaires parallèles.

::: proposition [Sources d'hétérogénéité]
Les composantes d'un même terme vectoriel ne peuvent différer que par trois
moyens :

1. les **données des feuilles** : les valeurs $\vec k$ et les numéros d'entrée
   $\vec c$ ;
2. le **routage** : les réindexations π et les fibres des réductions κ ;
3. la **concaténation** ‖.
:::

Les montants de retard ne forment pas une catégorie de plus : ce sont des
signaux comme les autres. Dans $V_1 @ V_2$, un vecteur $V_2$ de retards hétérogènes est donc un terme
dont les composantes diffèrent par l'un des trois moyens ci-dessus.

## Une contrainte locale, pas globale

La contrainte porte sur la **création** d'un nœud : un nœud porte une seule
opération. Elle n'interdit pas qu'un vecteur ait des composantes calculées par
des opérations différentes. Pour mettre une somme et un produit côte à côte, on
écrit :

$$W = {+}(A, B) \;‖\; {×}(C, D).$$

Un tel $W$ se consomme ensuite *uniformément* : $\sin(W)$, par exemple, est un
seul nœud de largeur 2.

L'hétérogénéité des opérations se paie donc en **nombre de nœuds** : il faut un
nœud par opération distincte et une concaténation. Elle ne limite pas
l'expressivité, comme le montre le plongement de la section suivante.

## Mesure

Un terme se représente par le graphe orienté acyclique (DAG, *directed
acyclic graph*) de ses sous-termes, où un sous-terme commun n'apparaît
qu'une fois : c'est le **partage**. On note $\#V$ le nombre de nœuds
distincts du DAG de $V$. Pour
un tuple $\vec S$ de termes scalaires, on note $\#\vec S$ le nombre de nœuds
scalaires distincts.

L'intérêt d'une écriture vectorielle $V$ d'un programme se mesure par le
rapport $\#φ(V) / \#V$, où φ est l'aplatissement défini plus loin. Ce rapport
vaut 1 pour un programme sans aucune régularité et tend vers $n$ pour un
`par(i,n,…)` parfaitement uniforme.

# Les deux traductions

## Plongement ι : 𝕊 → 𝕍₁

Tout signal se voit comme un vecteur de largeur 1 :

```math
\begin{aligned}
ι(k) &= (k) & ι(\mathtt{I}_c) &= \mathtt{I}[(c)]\\
ι(⋆(S_1, …, S_a)) &= ⋆(ι(S_1), …, ι(S_a)) & ι(S_1 @ S_2) &= ι(S_1) @ ι(S_2)\\
ι(X_i) &= X[(i)] & ι(⊕\{S_1, …, S_k\}) &= \mathsf{red}_⊕[(1, …, 1)]\big(ι(S_1) ‖ ⋯ ‖ ι(S_k)\big)
\end{aligned}
```

Les tuples deviennent des concaténations :

- si $\mathsf{def}⟦X⟧ = (S_1, …, S_n)$, on pose
  $\mathsf{def}_ι⟦X⟧ = ι(S_1) ‖ ⋯ ‖ ι(S_n)$ ;
- les sorties $(S_1, …, S_m)$ deviennent $ι(S_1) ‖ ⋯ ‖ ι(S_m)$.

::: proposition [Plongement]
Pour tout signal $S$, $⟦ι(S)⟧ = (⟦S⟧)$.
:::

Le langage scalaire est donc le fragment de 𝕍 où ⋆, @, les constantes et les
entrées sont de largeur 1, et où ‖ n'apparaît qu'en tête des définitions et des
sorties.

## Aplatissement φ : 𝕍ₙ → 𝕊ⁿ

L'aplatissement associe à un terme de largeur $n$ un $n$-uplet de termes
scalaires. On note $φ(V)_j$ sa $j$-ème composante. À chaque symbole $X$ de
largeur $n$, on associe un symbole scalaire $X^{\flat}$ (« $X$ aplati ») avec
$\mathsf{def}⟦X^{\flat}⟧ = φ(\mathsf{def}⟦X⟧)$.

```math
\begin{aligned}
φ(\vec k) &= (k_1, …, k_n)\\
φ(\mathtt{I}[\vec c]) &= (\mathtt{I}_{c_1}, …, \mathtt{I}_{c_n})\\
φ(⋆(V_1, …, V_a))_j &= ⋆\big(φ(V_1)_j, …, φ(V_a)_j\big)\\
φ(V_1 @ V_2)_j &= φ(V_1)_j @ φ(V_2)_j\\
φ(X) &= (X^{\flat}_1, …, X^{\flat}_n)\\
φ(ε) &= ()\\
φ(V_1 ‖ V_2) &= φ(V_1) ‖ φ(V_2)\\
φ(V[π])_j &= φ(V)_{π(j)}\\
φ(\mathsf{red}_⊕[κ](V))_i &= \widetilde{⊕}\,\{φ(V)_j \mid κ(j) = i\}
\end{aligned}
```

::: proposition [Correction de l'aplatissement]
Pour tout terme vectoriel $V$, $⟦φ(V)⟧ = ⟦V⟧$, composante par composante.
:::

::: proof
Par induction structurelle sur $V$ : chaque équation de φ reproduit
l'équation sémantique correspondante. Pour les symboles récursifs, on raisonne
en plus par récurrence sur $t$, sous la condition de causalité.
:::

Autrement dit, le diagramme suivant commute. On y note sem la sémantique ⟦·⟧
des termes vectoriels de largeur $n$, et semⁿ celle des tuples de termes
scalaires, appliquée composante par composante. Aplatir puis interpréter
donne la même chose qu'interpréter directement.

```category "Correction de l'aplatissement"
φ    : 𝕍ₙ -> 𝕊ⁿ
sem  : 𝕍ₙ -> 𝒟ⁿ
semⁿ : 𝕊ⁿ -> 𝒟ⁿ

semⁿ . φ = sem
```

::: proposition [Aplatissement du plongement]
Pour tout signal $S$, $φ(ι(S)) = (S)$, au renommage $X ↦ X^{\flat}$ près et
modulo AC.
:::

En identifiant $𝕊^1$ à 𝕊, cela s'écrit $φ ∘ ι = \mathrm{id}_𝕊$ : ι est une
**section** de φ. Le diagramme dessine l'identité de 𝕊 comme une boucle. Une
section est un monomorphisme (simplifiable à gauche), et φ, dont ι est une
section, est un épimorphisme (simplifiable à droite) : d'où la queue sur ι et la double pointe sur φ. La
réciproque est fausse : $ι ∘ φ ≠ \mathrm{id}$, puisque
l'aplatissement oublie la structure vectorielle que le plongement ne
reconstruit pas.

```category "Le plongement est une section de l'aplatissement"
ι  : 𝕊 -> 𝕍₁ (mono)
φ  : 𝕍₁ -> 𝕊 (epi)
id : 𝕊 -> 𝕊

φ . ι = id
```

L'aplatissement est la *scalarisation*. C'est ce que fait aujourd'hui la
propagation des boîtes, qui produit directement des termes de 𝕊.

Les réindexations non injectives ne dupliquent rien. Avec des arbres partagés
(*hash-consing*), $φ(V)_{π(j)}$ désigne le même nœud pour tous les $j$ de même
image.

## La vectorisation comme problème inverse

Vectoriser un tuple $\vec S$, c'est trouver un $V$ tel que $φ(V) = \vec S$, avec
$\#V$ petit. Une solution existe toujours : ι, en largeur 1. La section
« Vectorisation » caractérise les solutions et donne un algorithme.

# Lois structurelles

Plusieurs termes vectoriels ont le même aplatissement. Les lois suivantes
préservent φ, donc la sémantique.

```math
\begin{aligned}
&(L_1) & (V_1 ‖ V_2) ‖ V_3 &= V_1 ‖ (V_2 ‖ V_3), \qquad ε ‖ V = V = V ‖ ε\\
&(L_2) & V[\mathrm{id}] &= V, \qquad V[π][τ] = V[π ∘ τ]\\
&(L_3) & (V_1 ‖ V_2)[\mathrm{inj}_1] &= V_1, \qquad (V_1 ‖ V_2)[\mathrm{inj}_2] = V_2\\
&(L_4) & ⋆(V_1, …, V_a)[π] &= ⋆(V_1[π], …, V_a[π]), \qquad (V_1 @ V_2)[π] = V_1[π] @ V_2[π]\\
&(L_5) & ⋆(A_1 ‖ B_1, …, A_a ‖ B_a) &= {⋆}(A_1, …, A_a) ‖ {⋆}(B_1, …, B_a) \quad (|A_p| \text{ constant en } p)\\
&(L_6) & \vec k[π] &= (k_{π(1)}, …, k_{π(m)}), \qquad \mathtt{I}[\vec c][π] = \mathtt{I}[\vec c ∘ π]\\
&(L_7) & \mathsf{red}_⊕[\mathrm{id}](V) &= V\\
&(L_8) & \mathsf{red}_⊕[κ](\mathsf{red}_⊕[κ'](V)) &= \mathsf{red}_⊕[κ ∘ κ'](V)\\
&(L_9) & \mathsf{red}_⊕[κ](V[π]) &= \mathsf{red}_⊕[κ ∘ π^{-1}](V) \quad (π \text{ bijective})\\
&(L_{10}) & \mathsf{red}_⊕[[κ_A, κ_B]](A ‖ B) &= {⊕}\big(\mathsf{red}_⊕[κ_A](A), \mathsf{red}_⊕[κ_B](B)\big)
\end{aligned}
```

Dans $(L_3)$, $\mathrm{inj}_1$ et $\mathrm{inj}_2$ sont les injections
canoniques de $[|V_1|]$ et $[|V_2|]$ dans $[|V_1| + |V_2|]$. Dans $(L_6)$,
$\vec c ∘ π$ est la liste $(c_{π(1)}, …, c_{π(m)})$, en voyant $\vec c$ comme
une application $[n] → ℕ$. Dans $(L_{10})$,
$[κ_A, κ_B]$ est l'application qui vaut $κ_A$ sur les positions de $A$ et $κ_B$
sur celles de $B$, de même ensemble d'arrivée ; le ⊕ du membre droit est la
primitive binaire, appliquée composante par composante.

Les lois $(L_1)$ à $(L_7)$ préservent φ exactement. Les lois $(L_8)$ à
$(L_{10})$ réassocient ⊕ : elles préservent φ modulo AC, donc
$\mathsf{norm} ∘ φ$, où $\mathsf{norm} : 𝕊^n → 𝕊^n$ est la normalisation
scalaire du compilateur, qui ramène un tuple de termes à sa forme normale.

Deux remarques sur ces lois.

- **Le sens des lois $(L_4)$ et $(L_5)$ est un choix.** De gauche à droite,
  $(L_4)$ pousse les réindexations vers les feuilles et les symboles récursifs.
  Avec $(L_6)$, elle les fait disparaître partout ailleurs. De droite à gauche,
  $(L_5)$ **fusionne** deux nœuds de même opération : c'est la vectorisation.
  Les deux directions ne visent pas le même objectif.
- **Pousser une réindexation peut coûter du calcul.** Si π duplique (une
  diffusion, par exemple), $(L_4)$ de gauche à droite remplace un calcul de
  largeur 1 par un calcul de largeur $m$. En notant → l'application d'une loi
  orientée de gauche à droite :
  $$⋆(A, B)[(1,1,1)] \;→\; ⋆(A[(1,1,1)], B[(1,1,1)]).$$
  L'aplatissement reste le même grâce au partage, mais le terme vectoriel
  calcule trois fois la même valeur. Une forme normale vectorielle (section « La chaîne des formes ») devra
  arbitrer entre canonicité et coût.

## Réindexation, aplatissement et opérations

**Aplatissement.** On a $φ(V[π])_j = φ(V)_{π(j)}$ : la réindexation ne crée
aucun nœud scalaire. Avec des arbres partagés, une composante dupliquée
désigne le même nœud. Par exemple, si $V = ×((k_1, k_2), \mathtt{I}[(0, 1)])$,
alors

$$φ(V[(2, 2, 1)]) = \big(×\{k_2, \mathtt{I}_1\},\; ×\{k_2, \mathtt{I}_1\},\; ×\{k_1, \mathtt{I}_0\}\big),$$

où les deux premières composantes sont un seul et même nœud.

**Passage à travers une opération** $(L_4)$. Une réindexation peut descendre
à travers une opération appliquée composante par composante, puis être
absorbée par les feuilles $(L_6)$ :

$$×\big((k_1, k_2, k_3), \mathtt{I}[(0, 1, 2)]\big)[(3, 1)] = ×\big((k_1, k_2, k_3)[(3, 1)], \mathtt{I}[(0, 1, 2)][(3, 1)]\big) = ×\big((k_3, k_1), \mathtt{I}[(2, 0)]\big).$$

Quand π est une sélection, la descente fait **économiser** du calcul : on ne
calcule plus que les voies utiles, ici 2 au lieu de 3. Quand π duplique, elle
en fait **perdre** : on recalcule des voies identiques. La forme normale
vectorielle et la forme de calcul vectorielle, définies dans la section
« La chaîne des formes », ne choisiront donc pas toujours
le même sens.

**Groupes récursifs.** Une réindexation ne descend pas dans un symbole
récursif : $X[π]$ reste tel quel. La projection $X_i$ du langage scalaire est
le cas $π = (i)$, et la vectorisation (règle (Rec) de la phase 1, section « Vectorisation »)
rassemble des
projections d'un même groupe en une seule réindexation $X[(i_1, …, i_n)]$.

# Lecture catégorique

Les ensembles de positions $[n]$ et les applications entre eux organisent les
termes vectoriels en une famille $(𝕍_n)_{n ∈ ℕ}$. Une application entre
ensembles de positions agit sur cette famille de deux façons : par
réindexation et par réduction.

**La réindexation agit de façon contravariante.** À $π : [m] → [n]$ correspond
l'application $(·)[π] : 𝕍_n → 𝕍_m$, $V ↦ V[π]$ : la flèche change de sens.
Pour $τ : [l] → [m]$, la loi $(L_2)$ s'écrit $(·)[\mathrm{id}] = \mathrm{id}$
et $(·)[π ∘ τ] = (·)[τ] ∘ (·)[π]$ : la composition s'inverse. L'application $n ↦ 𝕍_n$ est donc un foncteur
**contravariant** sur les ensembles finis $[n]$.

**La réduction agit de façon covariante.** À $κ : [n] → [m]$ correspond
l'application $\mathsf{red}_⊕[κ] : 𝕍_n → 𝕍_m$, dans le même sens. Pour
$κ' : [l] → [n]$, les lois $(L_7)$ et $(L_8)$ s'écrivent
$\mathsf{red}_⊕[\mathrm{id}] = \mathrm{id}$ et
$\mathsf{red}_⊕[κ ∘ κ'] = \mathsf{red}_⊕[κ] ∘ \mathsf{red}_⊕[κ']$ : la
composition est conservée. Le foncteur est
cette fois **covariant**, modulo AC puisque $(L_8)$ réassocie ⊕.

**L'aplatissement est naturel.** Du côté scalaire, π et κ agissent sur les
tuples de termes par les applications $\tilde π$ et $\tilde κ$ suivantes,
sans rapport avec la notation $\widetilde{⊕}$ :

$$\tilde π : (S_1, …, S_n) ↦ (S_{π(1)}, …, S_{π(m)}), \qquad \tilde κ : (S_1, …, S_n) ↦ \big(\widetilde{⊕}\,\{S_j \mid κ(j) = i\}\big)_{i ∈ [m]}.$$

Les équations de φ pour $V[π]$ et pour $\mathsf{red}_⊕[κ](V)$ disent
exactement que les deux carrés suivants commutent : le premier strictement, le
second modulo AC, ce que rappelle la marque $=_{\mathrm{AC}}$ au centre du
second carré. Les flèches verticales sont l'aplatissement φ, aux largeurs
$n$ et $m$. Aplatir commute avec le routage : φ est une
**transformation naturelle** des termes vectoriels vers les tuples de termes
scalaires.

```category "Naturalité de φ pour la réindexation"
rπ : 𝕍ₙ -> 𝕍ₘ $(\cdot)[\pi]$
φₙ : 𝕍ₙ -> 𝕊ⁿ $\varphi$
φₘ : 𝕍ₘ -> 𝕊ᵐ $\varphi$
πt : 𝕊ⁿ -> 𝕊ᵐ $\tilde{\pi}$

φₘ . rπ = πt . φₙ
```

```category "Naturalité de φ pour la réduction, modulo AC"
rκ : 𝕍ₙ -> 𝕍ₘ $\mathsf{red}_\oplus[\kappa]$
φₙ : 𝕍ₙ -> 𝕊ⁿ $\varphi$
φₘ : 𝕍ₘ -> 𝕊ᵐ $\varphi$
κt : 𝕊ⁿ -> 𝕊ᵐ $\tilde{\kappa}$

φₘ . rκ = κt . φₙ $=_{\mathrm{AC}}$
```

C'est la forme précise de la dualité entre π et κ : la réindexation *lit*, et
agit de façon contravariante ; la réduction *accumule*, et agit de façon
covariante.

# La chaîne des formes

Le compilateur scalaire distingue déjà deux formes : la **forme normale**,
canonique, qui sert de référence, et la **forme de calcul**, qui réorganise les
calculs pour leur coût. La version vectorielle suit le même schéma.

| forme | rôle | obtenue par |
| :--- | :--- | :--- |
| $S_{\mathrm{N}}$, forme normale scalaire | référence canonique | la normalisation actuelle |
| $V_{\mathrm{N}}$, forme normale vectorielle | le plus de régularité possible | la vectorisation |
| $V_{\mathrm{C}}$, forme de calcul vectorielle | le moindre coût | les transformations de la section « La forme de calcul vectorielle » |

La génération de code part de $V_{\mathrm{C}}$.

## Critère de correction

Soit norm la normalisation scalaire. Les deux formes vectorielles doivent
vérifier :

$$\mathsf{norm}(φ(V_{\mathrm{N}})) = S_{\mathrm{N}} \qquad\text{et}\qquad \mathsf{norm}(φ(V_{\mathrm{C}})) = S_{\mathrm{N}}.$$

Comme $S_{\mathrm{N}}$ est représenté par des arbres partagés, cette égalité est une
comparaison de pointeurs. Chaque compilation peut donc **valider** son propre
résultat. Sans régularisation (ajout d'éléments
neutres, sous-section « Régularisation »), le critère se réduit à $φ(V_{\mathrm{N}}) = S_{\mathrm{N}}$ modulo AC.

On note 𝒩 ⊆ 𝕊ⁿ les tuples de termes scalaires en forme normale, $𝕍^{\mathrm{N}}$ et
$𝕍^{\mathrm{C}}$ les termes vectoriels en forme normale et en forme de calcul,
$\mathsf{vect} : 𝒩 → 𝕍^{\mathrm{N}}$ la vectorisation et $\mathsf{cf} : 𝕍^{\mathrm{N}} → 𝕍^{\mathrm{C}}$ le
passage à la forme de calcul. $φ^{\mathrm{N}}$ et $φ^{\mathrm{C}}$ sont l'aplatissement restreint à
ces deux ensembles. Le critère dit que le diagramme suivant commute :

```category "Chaîne des formes et critère de validation"
object 𝕍ᴺ $\mathbb{V}^{\mathrm{N}}$
object 𝕍ᶜ $\mathbb{V}^{\mathrm{C}}$
vect : 𝒩 -> 𝕍ᴺ
cf   : 𝕍ᴺ -> 𝕍ᶜ
φᴺ   : 𝕍ᴺ -> 𝕊ⁿ $\varphi^{\mathrm{N}}$
φᶜ   : 𝕍ᶜ -> 𝕊ⁿ $\varphi^{\mathrm{C}}$
norm : 𝕊ⁿ -> 𝒩
id   : 𝒩 -> 𝒩

norm . φᴺ . vect = id
norm . φᶜ . cf = norm . φᴺ
```

La première équation est le critère pour $V_{\mathrm{N}} = \mathsf{vect}(S_{\mathrm{N}})$ ;
l'identité de 𝒩 y figure comme une boucle. La seconde dit que la
forme de calcul ne change pas l'aplatissement normalisé. Ensemble, elles
donnent $\mathsf{norm} ∘ φ^{\mathrm{C}} ∘ \mathsf{cf} ∘ \mathsf{vect} = \mathrm{id}_𝒩$,
c'est-à-dire le critère pour $V_{\mathrm{C}}$.

## Canonicité

$V_{\mathrm{N}} = \mathsf{vect}(S_{\mathrm{N}})$, où vect est l'algorithme de la section suivante.
Si vect est une fonction déterministe de la *structure* de $S_{\mathrm{N}}$, deux
programmes de même forme normale scalaire ont la même forme normale
vectorielle : $V_{\mathrm{N}}$ hérite de la canonicité de $S_{\mathrm{N}}$. Cela exige que vect ne
dépende ni des adresses des nœuds ni d'un ordre de parcours non spécifié.

## Pourquoi vectoriser après la normalisation

Les avantages :

1. **Une correction vérifiable.** Le critère ci-dessus est simple et se
   contrôle à chaque compilation.
2. **Rien d'existant ne bouge.** La forme normale, le typage, les intervalles
   et les certificats restent scalaires.
3. **Une régularité retrouvée quelle que soit l'écriture.** La vectorisation
   ne dépend pas de la façon dont le programme a été écrit : `par`, routages à
   la main, bibliothèques. La normalisation efface en plus des différences
   d'écriture accidentelles entre les membres.

Les réserves :

1. **Pas de gain en temps de compilation.** Le DAG scalaire est construit en
   entier. Vectoriser après coup améliore le code produit, pas le temps de
   compilation. Seule une vectorisation pendant la propagation éviterait
   l'explosion pour un `par(i, n, …)` de très grande taille $n$.
2. **La normalisation crée des irrégularités.** Elle traite à part les cas
   particuliers (coefficients 0, 1 ou −1, retard nul). La régularisation par
   éléments neutres (sous-section « Régularisation ») sert à les réabsorber.

# Vectorisation

L'entrée est la forme normale scalaire $S_{\mathrm{N}}$, vue comme un DAG : un ensemble
𝒮 de nœuds partagés, et pour chaque nœud $s$ ses enfants $\mathsf{ch}(s)$,
ordonnés pour ⋆ et @, en multi-ensemble pour $⊕\{…\}$. Un **arc** va de
chaque nœud à chacun de ses enfants ; on note ℰ l'ensemble des arcs. L'ensemble 𝒮 n'est pas l'ensemble 𝒩
des tuples en forme normale de la section précédente.

Pour un nœud $s$ de la forme $⋆(S_1, …, S_a)$ ou $S_1 @ S_2$, on note $\mathsf{arg}_p(s)$, ou
$\mathsf{arg}_p\, s$, son $p$-ième enfant. Pour une feuille, on note $k(s)$ la
valeur d'une constante, $c(s)$ le numéro $c$ d'une entrée $\mathtt{I}_c$ et
$i(s)$ l'indice $i$ d'une projection $X_i$. Les racines sont le
tuple des sorties et les tuples de définition des groupes récursifs. Les
projections $X_i$ sont des **feuilles** du DAG : leurs définitions sont
atteintes par les racines.

## Têtes et signatures

La **tête** d'un nœud est son opération, sans ses données :

| nœud | tête |
| :--- | :--- |
| $k$ | Const |
| $\mathtt{I}_c$ | In |
| $X_i$ | Proj |
| $⋆(S_1, …, S_a)$ | ⋆ |
| $S_1 @ S_2$ | @ |
| $⊕\{S_1, …, S_k\}$ | ⊕{}, quel que soit le nombre d'opérandes |

On note $\mathsf{hd}(s)$ la tête du nœud $s$. La **hauteur** d'un nœud vaut 0
pour une feuille, et $1 + \max$ des hauteurs de ses enfants sinon. Elle est
finie, puisque les projections sont des feuilles.

La **signature** de profondeur $d$ prolonge la tête vers le bas :

- $σ_0(s) = \mathsf{hd}(s)$ ;
- $σ_{d+1}(s) = \mathsf{hd}(s)\big(σ_d(u_1), …, σ_d(u_a)\big)$ pour des
  enfants ordonnés $(u_1, …, u_a)$ ;
- $σ_{d+1}(s) = \mathsf{hd}(s)\{σ_d(u) \mid u ∈ \mathsf{ch}(s)\}$, un
  *ensemble*, pour un nœud ⊕{}.

Pour $d$ au moins égal à la hauteur de $s$, $σ_d(s)$ ne dépend plus de $d$ :
on note $σ_∞(s)$ cette valeur. C'est la forme abstraite du nœud, ses données
mises à part : la notion de « même forme abstraite » qu'utilise le
regroupement en familles du compilateur (option `-fam`,
`generator/families.hh`).

## Partitions vectorisables

::: definition [Partition vectorisable]
Une partition 𝒞 de 𝒮 en classes, chaque classe $C$ étant munie d'un ordre
$(s_1, …, s_{|C|})$ sur ses membres, où $|C|$ est le nombre de membres, est **vectorisable** si :

- **(U) uniformité** : les membres d'une classe ont tous la même tête ;
- **(P) projections** : les membres d'une classe de tête Proj sont des
  projections d'un même groupe ;
- **(A) acyclicité** : le graphe quotient $Q(𝒞)$, qui a un arc $C → D$ dès
  qu'un membre de $C$ a un enfant dans $D$, est acyclique.
:::

La condition (P) ne restreint rien : deux groupes $X$ et $Y$ peuvent toujours
être fusionnés en un groupe $XY$, avec
$\mathsf{def}⟦XY⟧ = \mathsf{def}⟦X⟧ ‖ \mathsf{def}⟦Y⟧$, en renommant $X_i$ en
$XY_i$ et $Y_j$ en $XY_{|X| + j}$. La sémantique ne change pas.

Les arcs ne passent jamais par une projection, puisque les projections sont
des feuilles. La récursion ne crée donc pas de cycle dans $Q(𝒞)$ : un cycle
du quotient est toujours un cycle « instantané », introduit par le
regroupement.

**Émission.** On associe à chaque classe $C$ un terme vectoriel $T_C$ de
largeur $|C|$. Il faut d'abord exprimer un tuple quelconque de nœuds.

::: definition [Rassemblement]
Soit $\vec u = (u_1, …, u_n)$ un tuple de nœuds. Soient $D_1, …, D_r$ les
classes des $u_j$, dans l'ordre de leur première apparition, et
$\mathsf{off}(D_q) = |D_1| + ⋯ + |D_{q−1}|$. On note $D(u)$ la classe d'un nœud
$u$ et $\mathsf{rg}(u)$ le rang de $u$ dans $D(u)$. Le **rassemblement** de $\vec u$ est

$$Γ(\vec u) = (T_{D_1} ‖ ⋯ ‖ T_{D_r})[π], \qquad π(j) = \mathsf{off}(D(u_j)) + \mathsf{rg}(u_j).$$

Si $r = 1$ et $π = \mathrm{id}$, on pose simplement $Γ(\vec u) = T_{D_1}$ :
c'est l'**alignement parfait**.
:::

Pour une classe $C = (s_1, …, s_n)$, on note
$\mathsf{arg}_p(C) = (\mathsf{arg}_p(s_1), …, \mathsf{arg}_p(s_n))$. Le terme
$T_C$ se définit selon la tête de $C$ :

```math
\begin{aligned}
\text{Const} &: & T_C &= (k(s_1), …, k(s_n))\\
\text{In} &: & T_C &= \mathtt{I}[(c(s_1), …, c(s_n))]\\
\text{Proj} &: & T_C &= X[(i(s_1), …, i(s_n))] \quad \text{où } X \text{ est le groupe commun}\\
⋆ &: & T_C &= ⋆\big(Γ(\mathsf{arg}_1(C)), …, Γ(\mathsf{arg}_a(C))\big)\\
@ &: & T_C &= Γ(\mathsf{arg}_1(C)) @ Γ(\mathsf{arg}_2(C))\\
⊕\{\} &: & T_C &= \mathsf{red}_⊕[κ]\big(Γ(\vec o)\big)
\end{aligned}
```

Dans le dernier cas, $\vec o$ est la concaténation des listes d'opérandes de
$s_1, …, s_n$, chacune dans l'ordre canonique, $o_l$ est le $l$-ième élément
de $\vec o$, et $κ(l)$ est l'indice du membre dont $o_l$ est un opérande. Le programme vectoriel est alors
$V_{\text{out}} = Γ(\text{sorties})$ et
$\mathsf{def}⟦X⟧ = Γ(\text{tuple de définition de } X)$.

::: theorem [Validité]
Pour toute partition vectorisable, l'émission est bien définie et
$φ(T_C)_j = s_j$ pour toute classe $C$ et tout $j$, modulo AC. En particulier
$φ(V_{\text{out}})$ est le tuple des sorties de $S_{\mathrm{N}}$, au renommage
$X ↦ X^{\flat}$ près.
:::

::: proof
$T_C$ ne fait référence qu'aux $T_D$ tels que $C → D$ dans $Q(𝒞)$. Comme
$Q(𝒞)$ est acyclique, on peut définir les $T_C$ et raisonner par récurrence
dans l'ordre topologique inverse ; les classes Proj ne font référence qu'à des
symboles. Par hypothèse de récurrence,
$φ(Γ(\vec u))_j = φ(T_{D(u_j)})_{\mathsf{rg}(u_j)} = u_j$. Dans le cas ⋆, on
obtient
$φ(T_C)_j = ⋆(\mathsf{arg}_1(s_j), …, \mathsf{arg}_a(s_j)) = s_j$. Dans le
cas ⊕{}, la fibre $κ^{-1}(j)$ rassemble exactement les opérandes de $s_j$, et
$\widetilde{⊕}$ d'au moins deux opérandes redonne $s_j$. Les autres cas sont
immédiats.
:::

Chaque nœud scalaire appartient à exactement une classe. Le programme
vectoriel calcule donc **chaque valeur scalaire une seule fois** ; les
rassemblements ne font que du routage. La partition en singletons est
toujours vectorisable, puisque $S_{\mathrm{N}}$ est un DAG : elle redonne le programme
scalaire, en largeur 1.

**Vectoriser, c'est donc choisir une partition vectorisable aussi grossière
que possible**, puis un ordre des membres qui limite les rassemblements. Les
trois phases suivantes construisent ce choix.

## Phase 1 : unification

On cherche des alignements dans deux sortes d'endroits :

- les **collections non ordonnées** : le tuple des sorties, les tuples de
  définition des groupes, les opérandes des nœuds ⊕{} ;
- les **positions** : la position $p$ des arguments d'une classe de tête ⋆
  ou @.

On construit la plus petite équivalence ≈ sur 𝒮 qui vérifie les règles
suivantes, où $d$ est un paramètre de profondeur.

- **(Graine)** Si $u$ et $u'$ appartiennent à une même collection non ordonnée
  et que $σ_d(u) = σ_d(u')$, alors $u ≈ u'$.
- **(Congruence)** Si $s ≈ s'$ ont la tête ⋆ ou @, et si
  $\mathsf{hd}(\mathsf{arg}_p\, s) = \mathsf{hd}(\mathsf{arg}_p\, s')$,
  alors $\mathsf{arg}_p\, s ≈ \mathsf{arg}_p\, s'$.
- **(Opérandes)** Si $s ≈ s'$ ont la tête ⊕{}, la réunion de leurs opérandes forme
  une collection non ordonnée, à laquelle s'applique (Graine).
- **(Rec)** Si $X_i ≈ Y_j$, les groupes $X$ et $Y$ sont fusionnés, et si
  $\mathsf{def}⟦X⟧_i$ et $\mathsf{def}⟦Y⟧_j$ ont la même tête, ils sont
  unifiés.

Une position établit déjà la correspondance entre les membres : la tête
suffit. Une collection non ordonnée n'en établit aucune : comparer les seules
têtes y fusionnerait des opérandes sans rapport, comme le montre l'exemple 2.
D'où les signatures. Avec $d = 0$, l'unification est agressive ; avec $d = ∞$,
elle n'aligne que des nœuds de même forme abstraite, comme les familles.

Toutes les classes de ≈ sont uniformes, puisque les règles n'unifient que des
nœuds de même tête. Après la règle (Rec), la condition (P) est satisfaite.

**Mise en œuvre.** On utilise une structure union-find et, pour chaque classe
$C$, une **table de signatures** $\mathsf{Tab}_C$ qui associe une classe à
chaque clé $(p, h)$ : $p$ est une position, ou ∗ pour la collection des
opérandes d'un ⊕{}, et $h$ est une tête, ou une signature pour ∗. L'invariant
est que $\mathsf{Tab}_C(p, h)$ est la classe qui contient tous les
$\mathsf{arg}_p(s)$ de tête $h$, pour $s ∈ C$. Fusionner deux classes, c'est
fusionner leurs tables ; une collision sur une clé déclenche une unification,
mise dans une liste de travail. Le tuple des sorties et les tuples de
définition se traitent comme des nœuds ⊕{} virtuels.

## Régularisation

Lors d'une collision, deux classes de têtes différentes peuvent se rencontrer
à la même position, ou dans la même collection. La régularisation permet de
**relever** une classe dans la tête de l'autre, grâce à des identités qui
préservent la sémantique :

```math
\begin{aligned}
&(\mathrm{Reg}_{\mathrm{AC}}) & u &≡ \widetilde{⊕}\,\{u\} && \text{relèvement dans une classe } ⊕\{\}\text{, } φ \text{ inchangé}\\
&(\mathrm{Reg}_e) & ⊕\{M\} &≡ ⊕\{M ⊎ \{e_⊕\}\} && x ≡ 1 · x, \quad x ≡ x + 0\\
&(\mathrm{Reg}_@) & u &≡ u @ 0 && \text{retard nul}\\
&(\mathrm{Reg}_0) & +\{M\} &≡ +\{M ⊎ \{×\{0, v\}\}\} && \text{terme manquant d'une somme}
\end{aligned}
```

Dans ces identités, $u ≡ v$ signifie que $u$ et $v$ ont la même sémantique.
$M$ est un multi-ensemble d'opérandes et ⊎ la réunion de multi-ensembles, qui
additionne les multiplicités. Dans $(\mathrm{Reg}_0)$, $v$ est le terme qu'il faudrait
ajouter à la somme pour suivre la **signature majoritaire** de la classe,
c'est-à-dire la signature la plus fréquente parmi ses membres ; multiplié par 0, il ne change pas la valeur de la somme.

$(\mathrm{Reg}_{\mathrm{AC}})$ ne change pas l'aplatissement : un singleton se réduit à
lui-même. Les trois autres le changent, et le critère de correction devient
alors $\mathsf{norm}(φ(V_{\mathrm{N}})) = S_{\mathrm{N}}$, la normalisation retirant exactement ce
qu'elles ajoutent.

La politique proposée :

- $(\mathrm{Reg}_{\mathrm{AC}})$ est toujours permis.
- $(\mathrm{Reg}_e)$ et $(\mathrm{Reg}_@)$ s'appliquent quand ils rendent un membre conforme à la
  signature majoritaire de sa classe.
- $(\mathrm{Reg}_0)$ ne s'applique que pour compléter un motif matriciel, dans la limite
  d'un budget de zéros, comme le fait déjà la passe `revealMatrix` du compilateur
  (`transform/revealMatrix.hh`), qui fait apparaître des produits
  matrice-vecteur, avec un budget initial de 10 %.

Un membre relevé devient un nœud de la tête visée. Ses enfants peuvent alors
s'unifier à leur tour : la régularisation se poursuit en profondeur.

## Phase 2 : acyclicité

La partition issue de l'unification peut violer (A). C'est le cas d'une chaîne
$s_2 = f(s_1)$, $s_1 = f(x)$, où $f$ est une primitive unaire et $x$ un nœud
quelconque, dont les deux maillons sont unifiés : la classe
$\{s_1, s_2\}$ est son propre enfant. On calcule les composantes fortement
connexes de $Q(𝒞)$, puis on **raffine par la hauteur** chaque classe d'une
composante non triviale, c'est-à-dire qui contient un cycle : on découpe la
classe en sous-classes de nœuds de même hauteur (hauteur définie avec les
signatures).

::: proposition [Acyclicité après raffinement]
Après ce raffinement, $Q(𝒞)$ est acyclique.
:::

::: proof
Un cycle du quotient raffiné se projette sur un cycle de l'ancien quotient,
donc reste dans une seule ancienne composante. Toutes les classes de cette
composante sont maintenant de hauteur uniforme. Or le long d'un arc, la
hauteur décroît strictement : le cycle est impossible.
:::

Le raffinement préserve (U) et (P). La partition obtenue est donc
vectorisable.

## Phase 3 : ordre et émission

L'ordre des membres se fixe **du haut vers le bas**, à partir des racines.
L'ordre du tuple des sorties fixe celui des classes qu'il rencontre. Pour une
classe $C$ déjà ordonnée, chaque clé $(p, h)$ de sa table ordonne les membres
de la classe visée selon l'ordre de $C$. Le premier ordre attribué l'emporte,
et les membres restants sont ajoutés à la suite. Une classe atteinte par un
seul parent, d'ordre cohérent, est alors en alignement parfait, sans
réindexation. Trouver l'ordre qui minimise le nombre de réindexations est un
problème combinatoire : l'ordre descendant n'est qu'une heuristique.

On émet ensuite les $T_C$ comme au théorème de validité, puis on simplifie les
réductions par les lois $(L_7)$ à $(L_{10})$ : une réduction dont les fibres
sont alignées sur des blocs devient une opération binaire composante par
composante.

## Complexité et déterminisme

Les coûts s'expriment en fonction du nombre $|𝒮|$ de nœuds et du nombre
$|ℰ|$ d'arcs du DAG de $S_{\mathrm{N}}$.

| étape | coût |
| :--- | :--- |
| unification, tables fusionnées de la plus petite dans la plus grande | $O((\lvert 𝒮 \rvert + \lvert ℰ \rvert) \log \lvert 𝒮 \rvert)$ |
| composantes fortement connexes et raffinement | $O(\lvert 𝒮 \rvert + \lvert ℰ \rvert)$ |
| ordre et émission | $O(\lvert 𝒮 \rvert + \lvert ℰ \rvert)$, plus la taille des rassemblements |

Pour que vect soit
déterministe, la liste de travail et le choix des représentants suivent
l'ordre canonique de $S_{\mathrm{N}}$, jamais les adresses des nœuds.

## Exemples

**Exemple 1 : gains, dont le premier vaut 1.** Le programme multiplie quatre
entrées par des gains $g_i$, avec $g_0 = 1$. La forme normale a supprimé la
multiplication par 1 :

$$\text{sorties} = \big(\mathtt{I}_0,\; ×\{g_1, \mathtt{I}_1\},\; ×\{g_2, \mathtt{I}_2\},\; ×\{g_3, \mathtt{I}_3\}\big).$$

- (Graine) sur les sorties : $\mathtt{I}_0$ est seul de sa tête, les trois
  produits s'unifient.
- Régularisation : $(\mathrm{Reg}_{\mathrm{AC}})$ puis $(\mathrm{Reg}_e)$ relèvent $\mathtt{I}_0$ en
  $×\{1, \mathtt{I}_0\}$, qui a la signature majoritaire.
- (Opérandes) : les opérandes se partagent en deux classes,
  $C_g = (1, g_1, g_2, g_3)$ et $C_{\mathtt{I}} = (\mathtt{I}_0, …, \mathtt{I}_3)$.
- Émission : on obtient une réduction alignée sur des blocs, que
  $(L_9)$, $(L_{10})$ et $(L_7)$ simplifient en

$$V_{\mathrm{N}} = ×\big((1, g_1, g_2, g_3),\; \mathtt{I}[(0, 1, 2, 3)]\big).$$

Un seul nœud de largeur 4. On a $\mathsf{norm}(φ(V_{\mathrm{N}})) = S_{\mathrm{N}}$, puisque la
normalisation retire le facteur 1.

**Exemple 2 : deux filtres de lissage.** Deux filtres indépendants du premier
ordre forment deux groupes récursifs, où les $a_i$ et les $b_i$ sont des
constantes :

```math
\begin{aligned}
\mathsf{def}⟦X⟧ &= \big(+\{×\{b_1, \mathtt{I}_1\},\; ×\{a_1, X_1 @ 1\}\}\big)\\
\mathsf{def}⟦Y⟧ &= \big(+\{×\{b_2, \mathtt{I}_2\},\; ×\{a_2, Y_1 @ 1\}\}\big)\\
\text{sorties} &= (X_1, Y_1)
\end{aligned}
```

- (Graine) sur les sorties : $X_1 ≈ Y_1$. (Rec) fusionne les groupes en
  $G = XY$ et unifie les deux sommes.
- (Opérandes) : les quatre produits forment une collection. Avec $d ≥ 1$, leurs
  signatures sont $×\{\text{Const}, \text{In}\}$ et
  $×\{\text{Const}, @\}$ : deux classes,
  $C_b = (×\{b_1, \mathtt{I}_1\}, ×\{b_2, \mathtt{I}_2\})$ et
  $C_a = (×\{a_1, X_1@1\}, ×\{a_2, Y_1@1\})$. Avec $d = 0$, les quatre produits
  seraient dans une seule classe et l'émission demanderait un entrelacement.
- (Opérandes) puis (Congruence) alignent $(b_1, b_2)$, $(\mathtt{I}_1, \mathtt{I}_2)$,
  $(a_1, a_2)$ et $(X_1 @ 1, Y_1 @ 1)$.
- Émission, après simplification des réductions :

$$\mathsf{def}⟦G⟧ = +\Big(×\big((b_1, b_2), \mathtt{I}[(1, 2)]\big),\; ×\big((a_1, a_2), G @ (1, 1)\big)\Big), \qquad V_{\text{out}} = G.$$

Un seul groupe récursif de largeur 2 : un filtre vectoriel. Le retard
$(1, 1)$ vient d'un seul nœud constant, rassemblé par la réindexation
$(1)[(1, 1)]$ et simplifié par $(L_6)$.

**Exemple 3 : une chaîne.** Soit $f$ une primitive unaire, $s_1 = f(\mathtt{I}_0)$ et $s_2 = f(s_1)$,
avec les sorties $(s_1, s_2)$.

- Avec $d = 0$, (Graine) unifie $s_1$ et $s_2$. (Congruence) n'unifie pas
  leurs arguments $\mathtt{I}_0$ et $s_1$, de têtes différentes.
- La classe $\{s_1, s_2\}$ a un arc vers elle-même, puisque $s_1$ est enfant
  de $s_2$. La phase 2 la raffine par la hauteur en $\{s_1\}$ et $\{s_2\}$.
- Avec $d ≥ 1$, les signatures $f(\text{In})$ et $f(f)$ diffèrent, et rien
  n'est unifié.

Dans les deux cas, le résultat est scalaire. Une récurrence le long d'un
vecteur ne se vectorise pas sans une construction de balayage.

## Où la vectorisation produit des réindexations

Le rassemblement $Γ$ est une concaténation de classes
suivie d'une réindexation. Une réindexation y apparaît dans trois cas :

- **Duplication.** Un même nœud figure plusieurs fois dans un tuple, par
  exemple un retard de 1 commun à plusieurs filtres. On obtient une
  diffusion : $(1)[(1, 1)]$ dans l'exemple 2.
- **Désalignement.** Les arguments d'une classe appartiennent à une classe
  rangée dans un autre ordre. On obtient une permutation.
- **Mélange de classes.** Les arguments viennent de plusieurs classes. On
  obtient une sélection dans leur concaténation, souvent un entrelacement.

Dans les deux derniers cas, la phase 3 cherche à rendre π égale à
l'identité ; l'alignement parfait est précisément l'absence de réindexation.

# La forme de calcul vectorielle

La forme de calcul vectorielle s'obtient à partir de $V_{\mathrm{N}}$ par des
transformations qui préservent $\mathsf{norm} ∘ φ$. Chacune est choisie selon
un modèle de coût.

1. **Voies neutres.** Une multiplication par $\vec 1$ sur toutes les voies
   disparaît : $×(\vec 1, V) → V$. Si seules certaines voies valent 1, on peut
   soit garder le nœud (avec des instructions SIMD, qui traitent plusieurs voies à la fois, une
   voie multipliée par 1 ne coûte presque
   rien), soit scinder la classe, au prix d'une concaténation et de
   réindexations.
2. **Voies absorbantes.** Les voies d'une réduction additive dont le terme est
   un produit par 0 sont retirées du domaine de κ :
   $\mathsf{red}_+[κ](V) → \mathsf{red}_+[κ ∘ θ](V[θ])$, où la sélection θ garde les
   voies non nulles. La transformation repose sur l'hypothèse 0 · v = 0, que
   la forme normale scalaire fait déjà en supprimant ces termes.
3. **Constantes.** Un nœud dont toutes les voies sont constantes est évalué.
4. **Scalarisation partielle.** Une classe plus étroite qu'un seuil est
   rendue scalaire : chaque voie redevient un nœud de largeur 1.
5. **Rassemblements.** Pour chaque $Γ$, il faut choisir entre une copie
   matérialisée et un accès indexé. Ce choix touche à la disposition en
   mémoire et prépare la génération de code.

La forme de calcul scalaire actuelle réécrit aussi les calculs pour leur coût.
Elle ne s'applique pas avant la vectorisation, qui perdrait sinon la
canonicité de son entrée. Ses réécritures devront plutôt être transposées en
réécritures de $V_{\mathrm{C}}$.

# Questions ouvertes

## Vectorisation

- **Profondeur des signatures.** Quelle valeur de $d$ par défaut ? Faut-il
  la faire varier selon la taille des collections ?
- **Politique de régularisation.** Seuil de majorité pour $(\mathrm{Reg}_e)$ et $(\mathrm{Reg}_@)$,
  budget de zéros pour $(\mathrm{Reg}_0)$.
- **Ordre des membres.** Peut-on approcher l'ordre qui minimise les
  réindexations mieux que par l'ordre descendant ?
- **Balayages.** Faut-il ajouter une construction de balayage pour
  vectoriser les récurrences le long d'un vecteur, du type `seq(i,n,f)` ?

## Forme de calcul vectorielle

- Quel modèle de coût pour arbitrer entre voies neutres gardées, scission et
  scalarisation ?
- Lesquelles des réécritures de la forme de calcul scalaire ont un analogue
  vectoriel ?

## Groupes récursifs

La fusion est tranchée : elle est toujours permise, et la règle (Rec) la
pratique. Reste la scission : faut-il scinder un groupe dont la définition est
$V_1 ‖ V_2$ quand $V_1$ ne dépend pas de la seconde moitié ?

## Construction depuis les boîtes

Avec la vectorisation après la normalisation, une propagation vectorielle
n'est plus nécessaire. Elle ne redeviendrait utile que si le temps de
compilation, proportionnel à la taille du DAG scalaire, devenait limitant. Le rapprochement esquissé en
version 0 devient :

| construction | traduction |
| :--- | :--- |
| `,` | ‖ |
| `:` | substitution |
| `<:` | $[π]$ non injective |
| `:>` | $\mathsf{red}_+[κ]$, avec $κ(j) = ((j − 1) \bmod m) + 1$ |
| `~` | symbole $X$ |
| `par(i,n,e(i))` | concaténation de $n$ termes, puis fusion par $(L_5)$ ; ou directement un $\vec k$ si $i$ n'intervient que comme donnée |

## Types

Le type d'un terme de largeur $n$ est un vecteur de $n$ types simples. Il en
faut une représentation compacte, uniforme par blocs, pour ne pas réintroduire
un coût en $O(n)$. La même question se pose pour les intervalles.

## Constructions laissées de côté

Horloges (↓, ↑), éléments d'interface (des feuilles à données, comme $\vec k$),
tables, fonctions étrangères.

# Index des notations

Chaque notation est donnée avec la section où elle est définie. Les sections
sont désignées par leur titre ; « scalaire » et « vectoriel » renvoient aux
sections sur le langage des signaux idéalisé et sur le langage des vecteurs de
signaux.

| notation | signification | définie dans |
| :--- | :--- | :--- |
| 𝕊 | termes scalaires | Objet |
| $𝕊^n$ | $n$-uplets de termes scalaires | Syntaxe (scalaire) |
| $𝒟 = ℤ → ℝ$ | signaux, fonctions du temps | Objet |
| ⟦·⟧ | sémantique d'un terme | Objet ; Sémantique (scalaire) |
| 𝒫, $a(⋆)$, $\hat⋆$ | primitives, arité, interprétation | Syntaxe (scalaire) |
| 𝒜, ⊕, $e_⊕$ | primitives associatives et commutatives, élément neutre | Syntaxe (scalaire) |
| $⊕\{S_1, …, S_k\}$ | nœud n-aire d'une primitive de 𝒜 | Syntaxe (scalaire) |
| modulo AC, $=_{\mathrm{AC}}$ | égalité aux associativité et commutativité de ⊕ près | Syntaxe (scalaire) |
| $\widetilde{⊕}\,M$ | $e_⊕$, $S$ ou $⊕\{M\}$ selon que $M$ a 0, 1 ou plusieurs éléments | Syntaxe (scalaire) |
| 𝒳, $X_i$, $\mathtt{I}_c$ | symboles récursifs, projection, entrée | Syntaxe (scalaire) |
| $\mathsf{def}⟦X⟧$, $\lvert X \rvert$ | définition d'un groupe récursif, sa largeur | Syntaxe (scalaire) |
| $𝕍_n$, 𝕍 | termes vectoriels de largeur $n$, leur réunion | Objet |
| $\lvert V \rvert$ | largeur d'un terme | Syntaxe (vectoriel) |
| $⟦V⟧_j$ | $j$-ème composante de $⟦V⟧ ∈ 𝒟^n$ | Syntaxe (vectoriel) |
| $[n]$, position, voie | ensemble des positions $\{1, …, n\}$ ; une position et le calcul qui s'y fait | Syntaxe (vectoriel) |
| $\vec k$, $(k_1, …, k_n)$, $\vec 1$, $\mathtt{I}[\vec c]$ | vecteurs de constantes et d'entrées | Syntaxe (vectoriel) |
| ε, ‖ | vecteur vide, concaténation | Syntaxe (vectoriel) |
| $V[π]$, $π : [m] → [n]$ | réindexation | Syntaxe (vectoriel) ; La réindexation π |
| $\mathsf{red}_⊕[κ](V)$, $κ : [n] → [m]$, $κ^{-1}(i)$ | réduction, fibre | Syntaxe (vectoriel) |
| $τ$ | seconde réindexation composée avec π | Composition |
| $R$ | matrice d'un `route` | Correspondance avec le routage de Faust |
| θ, δ | sélection et duplication d'une factorisation $π = θ ∘ δ$ | Classification |
| $⊢ V : n$, (W-…) | jugement et règles de largeur | Largeurs |
| ‖ sur les tuples, $λt.\, E$, $\hat{\bigoplus}_{j ∈ J}$ | concaténation des tuples, fonction $t ↦ E$, combinaison par $\hat⊕$ | Sémantique (vectoriel) |
| DAG, partage, $\#V$ | graphe des sous-termes, nombre de nœuds | Mesure |
| ι | plongement $𝕊 → 𝕍_1$ | Plongement |
| φ, $φ(V)_j$, $X^{\flat}$ | aplatissement, sa composante, symbole aplati | Aplatissement |
| sem, semⁿ | sémantique dans les diagrammes | Aplatissement |
| $(L_1)$ à $(L_{10})$, $\mathrm{inj}_1$, $\mathrm{inj}_2$, $[κ_A, κ_B]$, → | lois structurelles, loi orientée | Lois structurelles |
| norm | normalisation scalaire | Lois structurelles |
| $(·)[π]$, $\tilde π$, $\tilde κ$ | actions de π et κ | Lecture catégorique |
| $S_{\mathrm{N}}$, $V_{\mathrm{N}}$, $V_{\mathrm{C}}$ | formes normale scalaire, normale vectorielle, de calcul vectorielle | La chaîne des formes |
| 𝒩, $𝕍^{\mathrm{N}}$, $𝕍^{\mathrm{C}}$, vect, cf, $φ^{\mathrm{N}}$, $φ^{\mathrm{C}}$ | ensembles et applications de la chaîne des formes | Critère de correction |
| 𝒮, $\mathsf{ch}(s)$, arc, ℰ | nœuds, enfants, arcs du DAG de $S_{\mathrm{N}}$ | Vectorisation |
| $\mathsf{arg}_p(s)$, $k(s)$, $c(s)$, $i(s)$ | $p$-ième enfant, données des feuilles | Vectorisation |
| $\mathsf{hd}(s)$, Const, In, Proj | tête d'un nœud | Têtes et signatures |
| hauteur, $d$, $σ_d$, $σ_∞$ | hauteur, profondeur, signature de profondeur $d$, forme abstraite | Têtes et signatures |
| 𝒞, $C$, $\lvert C \rvert$, $Q(𝒞)$, (U), (P), (A) | partition, classe, quotient, conditions | Partitions vectorisables |
| $T_C$, $Γ$, $D(u)$, $\mathsf{rg}(u)$, $\mathsf{off}(D)$ | émission et rassemblement | Partitions vectorisables |
| ≈, (Graine), (Congruence), (Opérandes), (Rec), $\mathsf{Tab}_C$ | unification | Phase 1 |
| ≡, ⊎, $(\mathrm{Reg}_{\mathrm{AC}})$, $(\mathrm{Reg}_e)$, $(\mathrm{Reg}_@)$, $(\mathrm{Reg}_0)$, signature majoritaire | régularisation | Régularisation |
| $\lvert 𝒮 \rvert$, $\lvert ℰ \rvert$ | nombres de nœuds et d'arcs | Complexité et déterminisme |
