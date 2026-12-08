---
title: Du langage des signaux au langage des vecteurs de signaux
subtitle: Formalisation idéalisée — version 1, 8 décembre 2026
date: 8 décembre 2026
document-style: note-a4
language: fr
---

# Évolutions depuis la version précédente

Cette version développe la vectorisation, qui n'était qu'esquissée dans la
version 0 (sous-section « La vectorisation comme problème inverse »).

**Décisions prises**

- **La vectorisation a lieu après la normalisation.** Elle prend la forme
  normale scalaire et produit une forme normale vectorielle. Elle ne se fait
  pas à la volée pendant la propagation des boîtes. Les raisons et les
  réserves sont données dans la section « La chaîne des formes ».
- **Le langage 𝕍 reçoit une réduction** $\mathsf{red}_⊕[κ](V)$. Elle est
  nécessaire pour représenter les sommes et les produits n-aires de la forme
  normale, et elle traduit `:>`.
- **La régularisation par éléments neutres est permise** (x ≡ 1·x, x ≡ x + 0,
  x ≡ x@0), ainsi que par élément absorbant (un terme 0·v ajouté à une somme).
  Elle appartient à la forme normale vectorielle. Son retrait, quand il est
  rentable, appartient à la forme de calcul vectorielle.
- **Les groupes récursifs peuvent toujours être fusionnés.** La question
  ouverte de la version 0 est tranchée : la vectorisation fusionne les groupes
  dont les projections sont alignées.

**Ajouts**

- Dans 𝕊 : les nœuds n-aires associatifs et commutatifs $⊕\{S, …, S\}$, qui
  sont la façon dont la forme normale écrit les sommes et les produits.
- Dans 𝕍 : la réduction $\mathsf{red}_⊕[κ]$, avec sa règle de largeur
  (W-Red), sa sémantique, son plongement, son aplatissement et les lois
  $(L_7)$ à $(L_{10})$.
- La section « La chaîne des formes » : forme normale scalaire, forme normale
  vectorielle, forme de calcul vectorielle, et le critère de correction commun
  $\mathsf{norm}(φ(V)) = S_N$.
- La section « Vectorisation » : têtes et signatures, partitions
  vectorisables et théorème de validité, algorithme en trois phases
  (unification avec régularisation, acyclicité, ordre et émission),
  complexité, trois exemples.
- La section « La forme de calcul vectorielle ».

**Modifications**

- La sous-section « La vectorisation comme problème inverse » renvoie
  désormais à la section « Vectorisation ».
- La proposition « Sources d'hétérogénéité » compte les fibres de la
  réduction avec le routage.
- Les questions ouvertes sont réorganisées. La construction depuis les boîtes
  devient secondaire, et `:>` s'y traduit par une réduction.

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

Les notations suivent `ondemand-expressivee/signaux.md` : 𝕊 pour les signaux,
⟦·⟧ pour la sémantique, $\mathsf{def}⟦X⟧$ pour la définition d'un groupe
récursif, $\mathtt{I}_c$ pour l'entrée $c$.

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
écrit leurs applications répétées comme des nœuds n-aires $⊕\{S_1, …, S_k\}$,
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
égaux modulo l'associativité et la commutativité de ⊕ (égalité « modulo AC »).

Pour un multi-ensemble $M$ de signaux, on note $\widetilde{⊕}\,M$ le terme
$e_⊕$ si $M = ∅$, le terme $S$ si $M = \{S\}$, et $⊕\{M\}$ sinon.

À chaque symbole $X ∈ 𝒳$ est associée une définition, qui est un **tuple** de
signaux :

$$\mathsf{def}⟦X⟧ = (S_1, …, S_n) ∈ 𝕊^n, \qquad |X| \overset{\text{déf}}{=} n.$$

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

Les entrées sont données par des signaux $x_c : ℤ → ℝ$, nuls pour $t < 0$. Un
signal désigne une fonction du temps $⟦S⟧ : ℤ → ℝ$. On a $⟦S⟧(t) = 0$ pour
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

Un terme vectoriel désigne un élément de $𝕊^n$. Sa **largeur** $n ∈ ℕ$ est
connue statiquement. On note $[n] = \{1, …, n\}$.

```adt
V ::= K(k₁, …, kₙ)       (* vecteur de constantes, kⱼ réels *)
    | I(c₁, …, cₙ)       (* vecteur d'entrées, cⱼ entiers *)
    | ⋆(V, …, V)         (* une même primitive ⋆, composante par composante *)
    | V @ V              (* retard, composante par composante *)
    | X                  (* groupe récursif, vu comme un vecteur *)
    | ε                  (* vecteur vide *)
    | V ‖ V              (* concaténation *)
    | V[π]               (* réindexation, π : [m] → [n] *)
    | red⊕[κ](V)         (* réduction par ⊕ ∈ 𝒜 le long de κ : [n] → [m] *)
```

Dans la suite, on écrit $\vec k$ pour `K(k₁, …, kₙ)` et $\mathtt{I}[\vec c]$
pour `I(c₁, …, cₙ)`.

Une définition récursive est maintenant un **terme vectoriel** et non plus un
tuple de termes : $\mathsf{def}⟦X⟧ = V$. Un programme est un couple
$(\mathsf{def}, V_{\text{out}})$, où $V_{\text{out}}$ est un seul terme, de
largeur $m$.

La réindexation $V[π]$ couvre à elle seule toutes les opérations de routage :

| opération | π |
| :--- | :--- |
| projection de la composante $i$ | $π = (i)$, $m = 1$ |
| sélection d'un sous-vecteur | π injective |
| permutation | π bijective |
| duplication (`<:`) | π non injective |
| diffusion d'un scalaire sur $m$ composantes | $V$ de largeur 1, $π = (1, …, 1)$ |

La projection $X_i$ du langage scalaire s'écrit donc $X[(i)]$.

La réduction $\mathsf{red}_⊕[κ](V)$ est l'opération duale de la réindexation.
$V[π]$ *lit* : la composante $j$ du résultat est la composante $π(j)$ de $V$.
$\mathsf{red}_⊕[κ](V)$ *accumule* : la composante $i$ du résultat combine par ⊕
toutes les composantes $j$ de $V$ telles que $κ(j) = i$, c'est-à-dire la
**fibre** $κ^{-1}(i)$. Une fibre vide donne $e_⊕$. La réduction totale d'un
vecteur s'écrit avec $κ = (1, …, 1)$ ; la fusion `:>` de $r$ blocs de largeur
$m$ s'écrit avec $κ(j) = ((j − 1) \bmod m) + 1$.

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

Un terme de largeur $n$ désigne un $n$-uplet de signaux, $⟦V⟧ ∈ 𝕊^n$. On note
$⟦V⟧_j$ sa $j$-ème composante et $·$ la concaténation des tuples.

```math
\begin{aligned}
⟦\vec k⟧_j &= ⟦k_j⟧\\
⟦\mathtt{I}[\vec c]⟧_j &= ⟦\mathtt{I}_{c_j}⟧\\
⟦⋆(V_1, …, V_a)⟧_j &= λt.\; \hat⋆\big(⟦V_1⟧_j(t), …, ⟦V_a⟧_j(t)\big)\\
⟦V_1 @ V_2⟧_j &= λt.\; ⟦V_1⟧_j\big(t − ⟦V_2⟧_j(t)\big)\\
⟦X⟧ &= ⟦\mathsf{def}⟦X⟧⟧\\
⟦ε⟧ &= ()\\
⟦V_1 ‖ V_2⟧ &= ⟦V_1⟧ · ⟦V_2⟧\\
⟦V[π]⟧_j &= ⟦V⟧_{π(j)}\\
⟦\mathsf{red}_⊕[κ](V)⟧_i &= λt.\; \textstyle\hat{\bigoplus}_{j ∈ κ^{-1}(i)} ⟦V⟧_j(t) \quad (e_⊕ \text{ si } κ^{-1}(i) = ∅)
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
signaux comme les autres. Un vecteur de retards hétérogènes est donc un $V_2$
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

On note $\#V$ le nombre de nœuds distincts du DAG de $V$, partage compris. Pour
un tuple $\vec S$ de termes scalaires, on note $\#\vec S$ le nombre de nœuds
scalaires distincts.

L'intérêt d'une écriture vectorielle $V$ d'un programme se mesure par le
rapport $\#φ(V) / \#V$, où φ est l'aplatissement défini plus loin. Ce rapport
vaut 1 pour un programme sans aucune régularité et tend vers $n$ pour un
`par(i,n,…)` parfaitement uniforme.

# Les deux traductions

## Plongement ι : 𝕊 → 𝕍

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

## Aplatissement φ : 𝕍 → 𝕊ⁿ

L'aplatissement associe à un terme de largeur $n$ un $n$-uplet de termes
scalaires. On note $φ(V)_j$ sa $j$-ème composante. À chaque symbole $X$ de
largeur $n$, on associe un symbole scalaire $\hat X$ avec
$\mathsf{def}⟦\hat X⟧ = φ(\mathsf{def}⟦X⟧)$.

```math
\begin{aligned}
φ(\vec k) &= (k_1, …, k_n)\\
φ(\mathtt{I}[\vec c]) &= (\mathtt{I}_{c_1}, …, \mathtt{I}_{c_n})\\
φ(⋆(V_1, …, V_a))_j &= ⋆\big(φ(V_1)_j, …, φ(V_a)_j\big)\\
φ(V_1 @ V_2)_j &= φ(V_1)_j @ φ(V_2)_j\\
φ(X) &= (\hat X_1, …, \hat X_n)\\
φ(ε) &= ()\\
φ(V_1 ‖ V_2) &= φ(V_1) · φ(V_2)\\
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

::: proposition [Aplatissement du plongement]
Pour tout signal $S$, $φ(ι(S)) = (S)$, au renommage $X ↦ \hat X$ près et
modulo AC.
:::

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
&(L_2) & V[\mathrm{id}] &= V, \qquad V[π][σ] = V[π ∘ σ]\\
&(L_3) & (V_1 ‖ V_2)[\mathrm{inj}_1] &= V_1, \qquad (V_1 ‖ V_2)[\mathrm{inj}_2] = V_2\\
&(L_4) & ⋆(V_1, …, V_a)[π] &= ⋆(V_1[π], …, V_a[π]), \qquad (V_1 @ V_2)[π] = V_1[π] @ V_2[π]\\
&(L_5) & ⋆(A_1 ‖ B_1, …, A_a ‖ B_a) &= {⋆}(A_1, …, A_a) ‖ {⋆}(B_1, …, B_a) \quad (|A_p| \text{ constant en } p)\\
&(L_6) & \vec k[π] &= (k_{π(1)}, …, k_{π(m)}), \qquad \mathtt{I}[\vec c][π] = \mathtt{I}[\vec c ∘ π]\\
&(L_7) & \mathsf{red}_⊕[\mathrm{id}](V) &= V\\
&(L_8) & \mathsf{red}_⊕[κ](\mathsf{red}_⊕[κ'](V)) &= \mathsf{red}_⊕[κ ∘ κ'](V)\\
&(L_9) & \mathsf{red}_⊕[κ](V[π]) &= \mathsf{red}_⊕[κ ∘ π^{-1}](V) \quad (π \text{ bijective})\\
&(L_{10}) & \mathsf{red}_⊕[κ_A + κ_B](A ‖ B) &= {⊕}\big(\mathsf{red}_⊕[κ_A](A), \mathsf{red}_⊕[κ_B](B)\big)
\end{aligned}
```

Dans $(L_3)$, $\mathrm{inj}_1$ et $\mathrm{inj}_2$ sont les injections
canoniques de $[|V_1|]$ et $[|V_2|]$ dans $[|V_1| + |V_2|]$. Dans $(L_{10})$,
$κ_A + κ_B$ est l'application qui vaut $κ_A$ sur les positions de $A$ et $κ_B$
sur celles de $B$, de même ensemble d'arrivée ; le ⊕ du membre droit est la
primitive binaire, appliquée composante par composante.

Les lois $(L_1)$ à $(L_7)$ préservent φ exactement. Les lois $(L_8)$ à
$(L_{10})$ réassocient ⊕ : elles préservent φ modulo AC, donc
$\mathsf{norm} ∘ φ$, où norm est la normalisation scalaire.

Deux remarques sur ces lois.

- **Le sens des lois $(L_4)$ et $(L_5)$ est un choix.** De gauche à droite,
  $(L_4)$ pousse les réindexations vers les feuilles et les symboles récursifs.
  Avec $(L_6)$, elle les fait disparaître partout ailleurs. De droite à gauche,
  $(L_5)$ **fusionne** deux nœuds de même opération : c'est la vectorisation.
  Les deux directions ne visent pas le même objectif.
- **Pousser une réindexation peut coûter du calcul.** Si π duplique (une
  diffusion, par exemple), $(L_4)$ de gauche à droite remplace un calcul de
  largeur 1 par un calcul de largeur $m$. Ainsi
  $$⋆(A, B)[(1,1,1)] \;→\; ⋆(A[(1,1,1)], B[(1,1,1)]).$$
  L'aplatissement reste le même grâce au partage, mais le terme vectoriel
  calcule trois fois la même valeur. Une forme normale vectorielle devra arbitrer entre canonicité et
  coût.

# La chaîne des formes

Le compilateur scalaire distingue déjà deux formes : la **forme normale**,
canonique, qui sert de référence, et la **forme de calcul**, qui réorganise les
calculs pour leur coût. La version vectorielle suit le même schéma.

| forme | rôle | obtenue par |
| :--- | :--- | :--- |
| $S_N$, forme normale scalaire | référence canonique | la normalisation actuelle |
| $V_N$, forme normale vectorielle | le plus de régularité possible | la vectorisation |
| $V_C$, forme de calcul vectorielle | le moindre coût | la dérégularisation et la scalarisation partielle |

La génération de code part de $V_C$.

## Critère de correction

Soit norm la normalisation scalaire. Les deux formes vectorielles doivent
vérifier :

$$\mathsf{norm}(φ(V_N)) = S_N \qquad\text{et}\qquad \mathsf{norm}(φ(V_C)) = S_N.$$

Comme $S_N$ est représenté par des arbres partagés, cette égalité est une
comparaison de pointeurs. Chaque compilation peut donc **valider** son propre
résultat. Sans régularisation, le critère se réduit à $φ(V_N) = S_N$ modulo AC.

## Canonicité

$V_N = \mathsf{vect}(S_N)$, où vect est l'algorithme de la section suivante.
Si vect est une fonction déterministe de la *structure* de $S_N$, deux
programmes de même forme normale scalaire ont la même forme normale
vectorielle : $V_N$ hérite de la canonicité de $S_N$. Cela exige que vect ne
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
   l'explosion pour $N$ très grand.
2. **La normalisation crée des irrégularités.** Elle traite à part les cas
   particuliers (coefficients 0, 1 ou −1, retard nul). La régularisation par
   éléments neutres sert à les réabsorber.

# Vectorisation

L'entrée est la forme normale scalaire $S_N$, vue comme un DAG : un ensemble
𝒩 de nœuds partagés, et pour chaque nœud $s$ ses enfants $\mathsf{ch}(s)$,
ordonnés pour ⋆ et @, en multi-ensemble pour $⊕\{…\}$. Les racines sont le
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
| $⊕\{S_1, …, S_k\}$ | ⊕{}, quel que soit $k$ |

La **signature** de profondeur $d$ prolonge la tête vers le bas :

- $σ_0(s) = \mathsf{hd}(s)$ ;
- $σ_{d+1}(s) = \mathsf{hd}(s)\big(σ_d(s_1), …, σ_d(s_a)\big)$ pour des
  enfants ordonnés ;
- $σ_{d+1}(s) = \mathsf{hd}(s)\{σ_d(u) \mid u ∈ \mathsf{ch}(s)\}$, un
  *ensemble*, pour un nœud ⊕{}.

$σ_∞$ est la forme abstraite d'un nœud, ses données mises à part : c'est la
notion de « même forme abstraite » des familles du compilateur.

## Partitions vectorisables

::: definition [Partition vectorisable]
Une partition 𝒞 de 𝒩 en classes, chaque classe $C$ étant munie d'un ordre
$(c_1, …, c_{|C|})$ sur ses membres, est **vectorisable** si :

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
$\mathsf{off}(D_q) = |D_1| + ⋯ + |D_{q−1}|$. On note $\mathsf{rg}(u)$ le rang
de $u$ dans sa classe. Le **rassemblement** de $\vec u$ est

$$Γ(\vec u) = (T_{D_1} ‖ ⋯ ‖ T_{D_r})[π], \qquad π(j) = \mathsf{off}(D(u_j)) + \mathsf{rg}(u_j).$$

Si $r = 1$ et $π = \mathrm{id}$, on pose simplement $Γ(\vec u) = T_{D_1}$ :
c'est l'**alignement parfait**.
:::

Pour une classe $C = (c_1, …, c_n)$, on note
$\mathsf{arg}_p(C) = (\mathsf{arg}_p(c_1), …, \mathsf{arg}_p(c_n))$. Le terme
$T_C$ se définit selon la tête de $C$ :

```math
\begin{aligned}
\text{Const} &: & T_C &= (k(c_1), …, k(c_n))\\
\text{In} &: & T_C &= \mathtt{I}[(c(c_1), …, c(c_n))]\\
\text{Proj} &: & T_C &= X[(i(c_1), …, i(c_n))] \quad \text{où } X \text{ est le groupe commun}\\
⋆ &: & T_C &= ⋆\big(Γ(\mathsf{arg}_1(C)), …, Γ(\mathsf{arg}_a(C))\big)\\
@ &: & T_C &= Γ(\mathsf{arg}_1(C)) @ Γ(\mathsf{arg}_2(C))\\
⊕\{\} &: & T_C &= \mathsf{red}_⊕[κ]\big(Γ(\vec o)\big)
\end{aligned}
```

Dans le dernier cas, $\vec o$ est la concaténation des listes d'opérandes de
$c_1, …, c_n$, chacune dans l'ordre canonique, et $κ(l)$ est l'indice du
membre dont $o_l$ est un opérande. Le programme vectoriel est alors
$V_{\text{out}} = Γ(\text{sorties})$ et
$\mathsf{def}⟦X⟧ = Γ(\text{tuple de définition de } X)$.

::: theorem [Validité]
Pour toute partition vectorisable, l'émission est bien définie et
$φ(T_C)_j = c_j$ pour toute classe $C$ et tout $j$, modulo AC. En particulier
$φ(V_{\text{out}})$ est le tuple des sorties de $S_N$, au renommage
$X ↦ \hat X$ près.
:::

::: proof
$T_C$ ne fait référence qu'aux $T_D$ tels que $C → D$ dans $Q(𝒞)$. Comme
$Q(𝒞)$ est acyclique, on peut définir les $T_C$ et raisonner par récurrence
dans l'ordre topologique inverse ; les classes Proj ne font référence qu'à des
symboles. Par hypothèse de récurrence,
$φ(Γ(\vec u))_j = φ(T_{D(u_j)})_{\mathsf{rg}(u_j)} = u_j$. Dans le cas ⋆, on
obtient
$φ(T_C)_j = ⋆(\mathsf{arg}_1(c_j), …, \mathsf{arg}_a(c_j)) = c_j$. Dans le
cas ⊕{}, la fibre $κ^{-1}(j)$ rassemble exactement les opérandes de $c_j$, et
$\widetilde{⊕}$ d'au moins deux opérandes redonne $c_j$. Les autres cas sont
immédiats.
:::

Chaque nœud scalaire appartient à exactement une classe. Le programme
vectoriel calcule donc **chaque valeur scalaire une seule fois** ; les
rassemblements ne font que du routage. La partition en singletons est
toujours vectorisable, puisque $S_N$ est un DAG : elle redonne le programme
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

On construit la plus petite équivalence ≈ sur 𝒩 qui vérifie les règles
suivantes, où $d$ est un paramètre de profondeur.

- **(Graine)** Si $u$ et $u'$ appartiennent à une même collection non ordonnée
  et que $σ_d(u) = σ_d(u')$, alors $u ≈ u'$.
- **(Congruence)** Si $s ≈ s'$ ont la tête ⋆ ou @, et si
  $\mathsf{hd}(\mathsf{arg}_p\, s) = \mathsf{hd}(\mathsf{arg}_p\, s')$,
  alors $\mathsf{arg}_p\, s ≈ \mathsf{arg}_p\, s'$.
- **(AC)** Si $s ≈ s'$ ont la tête ⊕{}, la réunion de leurs opérandes forme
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
&(N_{\mathrm{AC}}) & u &≡ \widetilde{⊕}\,\{u\} && \text{relèvement dans une classe ⊕\{\}, φ inchangé}\\
&(N_e) & ⊕\{M\} &≡ ⊕\{M ⊎ \{e_⊕\}\} && x ≡ 1 · x, \quad x ≡ x + 0\\
&(N_@) & u &≡ u @ 0 && \text{retard nul}\\
&(N_0) & +\{M\} &≡ +\{M ⊎ \{×\{0, v\}\}\} && \text{terme manquant d'une somme}
\end{aligned}
```

$(N_{\mathrm{AC}})$ ne change pas l'aplatissement : un singleton se réduit à
lui-même. Les trois autres le changent, et le critère de correction devient
alors $\mathsf{norm}(φ(V_N)) = S_N$, la normalisation retirant exactement ce
qu'elles ajoutent.

La politique proposée :

- $(N_{\mathrm{AC}})$ est toujours permis.
- $(N_e)$ et $(N_@)$ s'appliquent quand ils rendent un membre conforme à la
  signature majoritaire de sa classe.
- $(N_0)$ ne s'applique que pour compléter un motif matriciel, dans la limite
  d'un budget de zéros, comme le fait déjà `revealMatrix` (10 % au départ).

Un membre relevé devient un nœud de la tête visée. Ses enfants peuvent alors
s'unifier à leur tour : la régularisation se poursuit en profondeur.

## Phase 2 : acyclicité

La partition issue de l'unification peut violer (A). C'est le cas d'une chaîne
$s_2 = f(s_1)$, $s_1 = f(x)$ dont les deux maillons sont unifiés : la classe
$\{s_1, s_2\}$ est son propre enfant. On calcule les composantes fortement
connexes de $Q(𝒞)$, puis on **raffine par la hauteur** chaque classe d'une
composante non triviale. La hauteur d'un nœud vaut 0 pour une feuille et
$1 + \max$ de la hauteur des enfants sinon.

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

| étape | coût |
| :--- | :--- |
| unification, tables fusionnées de la plus petite dans la plus grande | $O((N + E) \log N)$ |
| composantes fortement connexes et raffinement | $O(N + E)$ |
| ordre et émission | $O(N + E)$, plus la taille des rassemblements |

$N$ est le nombre de nœuds et $E$ le nombre d'arcs de $S_N$. Pour que vect soit
déterministe, la liste de travail et le choix des représentants suivent
l'ordre canonique de $S_N$, jamais les adresses des nœuds.

## Exemples

**Exemple 1 : gains, dont le premier vaut 1.** Le programme multiplie quatre
entrées par des gains $c_i$, avec $c_0 = 1$. La forme normale a supprimé la
multiplication par 1 :

$$\text{sorties} = \big(\mathtt{I}_0,\; ×\{c_1, \mathtt{I}_1\},\; ×\{c_2, \mathtt{I}_2\},\; ×\{c_3, \mathtt{I}_3\}\big).$$

- (Graine) sur les sorties : $\mathtt{I}_0$ est seul de sa tête, les trois
  produits s'unifient.
- Régularisation : $(N_{\mathrm{AC}})$ puis $(N_e)$ relèvent $\mathtt{I}_0$ en
  $×\{1, \mathtt{I}_0\}$, qui a la signature majoritaire.
- (AC) : les opérandes se partagent en deux classes,
  $K = (1, c_1, c_2, c_3)$ et $J = (\mathtt{I}_0, …, \mathtt{I}_3)$.
- Émission : on obtient une réduction alignée sur des blocs, que
  $(L_9)$, $(L_{10})$ et $(L_7)$ simplifient en

$$V_N = ×\big((1, c_1, c_2, c_3),\; \mathtt{I}[(0, 1, 2, 3)]\big).$$

Un seul nœud de largeur 4. On a $\mathsf{norm}(φ(V_N)) = S_N$, puisque la
normalisation retire le facteur 1.

**Exemple 2 : deux filtres de lissage.** Deux filtres indépendants du premier
ordre forment deux groupes récursifs :

```math
\begin{aligned}
\mathsf{def}⟦X⟧ &= \big(+\{×\{b_1, \mathtt{I}_1\},\; ×\{a_1, X_1 @ 1\}\}\big)\\
\mathsf{def}⟦Y⟧ &= \big(+\{×\{b_2, \mathtt{I}_2\},\; ×\{a_2, Y_1 @ 1\}\}\big)\\
\text{sorties} &= (X_1, Y_1)
\end{aligned}
```

- (Graine) sur les sorties : $X_1 ≈ Y_1$. (Rec) fusionne les groupes en
  $G = XY$ et unifie les deux sommes.
- (AC) : les quatre produits forment une collection. Avec $d ≥ 1$, leurs
  signatures sont $×\{\text{Const}, \text{In}\}$ et
  $×\{\text{Const}, @\}$ : deux classes,
  $B = (×\{b_1, \mathtt{I}_1\}, ×\{b_2, \mathtt{I}_2\})$ et
  $A = (×\{a_1, X_1@1\}, ×\{a_2, Y_1@1\})$. Avec $d = 0$, les quatre produits
  seraient dans une seule classe et l'émission demanderait un entrelacement.
- (AC) puis (Congruence) alignent $(b_1, b_2)$, $(\mathtt{I}_1, \mathtt{I}_2)$,
  $(a_1, a_2)$ et $(X_1 @ 1, Y_1 @ 1)$.
- Émission, après simplification des réductions :

$$\mathsf{def}⟦G⟧ = +\Big(×\big((b_1, b_2), \mathtt{I}[(1, 2)]\big),\; ×\big((a_1, a_2), G @ (1, 1)\big)\Big), \qquad V_{\text{out}} = G.$$

Un seul groupe récursif de largeur 2 : un filtre vectoriel. Le retard
$(1, 1)$ vient d'un seul nœud constant, rassemblé par la réindexation
$(1)[(1, 1)]$ et simplifié par $(L_6)$.

**Exemple 3 : une chaîne.** Soit $s_1 = f(\mathtt{I}_0)$ et $s_2 = f(s_1)$,
avec les sorties $(s_1, s_2)$.

- Avec $d = 0$, (Graine) unifie $s_1$ et $s_2$. (Congruence) n'unifie pas
  leurs arguments $\mathtt{I}_0$ et $s_1$, de têtes différentes.
- La classe $\{s_1, s_2\}$ a un arc vers elle-même, puisque $s_1$ est enfant
  de $s_2$. La phase 2 la raffine par la hauteur en $\{s_1\}$ et $\{s_2\}$.
- Avec $d ≥ 1$, les signatures $f(\text{In})$ et $f(f)$ diffèrent, et rien
  n'est unifié.

Dans les deux cas, le résultat est scalaire. Une récurrence le long d'un
vecteur ne se vectorise pas sans une construction de balayage.

# La forme de calcul vectorielle

La forme de calcul vectorielle s'obtient à partir de $V_N$ par des
transformations qui préservent $\mathsf{norm} ∘ φ$. Chacune est choisie selon
un modèle de coût.

1. **Voies neutres.** Une multiplication par $\vec 1$ sur toutes les voies
   disparaît : $×(\vec 1, V) → V$. Si seules certaines voies valent 1, on peut
   soit garder le nœud (en SIMD, une voie multipliée par 1 ne coûte presque
   rien), soit scinder la classe, au prix d'une concaténation et de
   réindexations.
2. **Voies absorbantes.** Les voies d'une réduction additive dont le terme est
   un produit par 0 sont retirées du domaine de κ :
   $\mathsf{red}_+[κ](V) → \mathsf{red}_+[κ ∘ ι](V[ι])$, où ι sélectionne les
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
réécritures de $V_C$.

# Questions ouvertes

## Vectorisation

- **Profondeur des signatures.** Quelle valeur de $d$ par défaut ? Faut-il
  la faire varier selon la taille des collections ?
- **Politique de régularisation.** Seuil de majorité pour $(N_e)$ et $(N_@)$,
  budget de zéros pour $(N_0)$.
- **Ordre des membres.** Peut-on approcher l'ordre qui minimise les
  réindexations mieux que par l'ordre descendant ?
- **Balayages.** Faut-il ajouter une construction de balayage pour
  vectoriser les récurrences le long d'un vecteur, du type `seq(i,N,f)` ?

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
compilation en $O(N)$ devenait limitant. Le rapprochement esquissé en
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
