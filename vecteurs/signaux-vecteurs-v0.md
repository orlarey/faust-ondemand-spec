---
title: Du langage des signaux au langage des vecteurs de signaux
subtitle: Formalisation idéalisée — version 0, 8 décembre 2026
date: 8 décembre 2026
document-style: note-a4
language: fr
---

# Évolutions depuis la version précédente

Version initiale.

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
   aplatissement.

Les notations suivent `ondemand-expressivee/signaux.md` : 𝕊 pour les signaux,
⟦·⟧ pour la sémantique, $\mathsf{def}⟦X⟧$ pour la définition d'un groupe
récursif, $\mathtt{I}_c$ pour l'entrée $c$.

Les horloges (↓, ↑), les éléments d'interface, les tables, les fonctions
étrangères et les sons sont laissés de côté.

# Le langage des signaux idéalisé

## Syntaxe

On se donne un ensemble 𝒫 de primitives numériques. Chaque $⋆ ∈ 𝒫$ a une arité
$a(⋆) ∈ ℕ$ et une interprétation $\hat⋆ : ℝ^{a(⋆)} → ℝ$. On se donne aussi un
ensemble 𝒳 de symboles récursifs. Les signaux sont engendrés par la grammaire
suivante.

```adt
S ::= k                  (* constante, k ∈ ℝ *)
    | I(c)               (* entrée audio numéro c ∈ ℕ *)
    | ⋆(S, …, S)         (* application d'une primitive ⋆ ∈ 𝒫, d'arité a(⋆) *)
    | S @ S              (* S₁ retardé de S₂ échantillons *)
    | X(i)               (* i-ème composante du groupe récursif X ∈ 𝒳 *)
```

Dans la suite, on écrit $\mathtt{I}_c$ pour `I(c)` et $X_i$ pour `X(i)`.

À chaque symbole $X ∈ 𝒳$ est associée une définition, qui est un **tuple** de
signaux :

$$\mathsf{def}⟦X⟧ = (S_1, …, S_n) ∈ 𝕊^n, \qquad |X| \overset{\text{déf}}{=} n.$$

Un **programme** est un couple $(\mathsf{def}, (S_1, …, S_m))$ : un environnement
de définitions récursives et le tuple des $m$ sorties.

::: definition [Bonne formation]
- $⋆(S_1, …, S_a)$ exige $a = a(⋆)$.
- $X_i$ exige $1 ≤ i ≤ |X|$.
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
⟦X_i⟧(t) &= ⟦S_i⟧(t) \quad \text{avec } \mathsf{def}⟦X⟧ = (S_1, …, S_n)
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
⟦V[π]⟧_j &= ⟦V⟧_{π(j)}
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
2. le **routage** π ;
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
ι(X_i) &= X[(i)]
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
φ(V[π])_j &= φ(V)_{π(j)}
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
Pour tout signal $S$, $φ(ι(S)) = (S)$, au renommage $X ↦ \hat X$ près.
:::

L'aplatissement est la *scalarisation*. C'est ce que fait aujourd'hui la
propagation des boîtes, qui produit directement des termes de 𝕊.

Les réindexations non injectives ne dupliquent rien. Avec des arbres partagés
(*hash-consing*), $φ(V)_{π(j)}$ désigne le même nœud pour tous les $j$ de même
image.

## La vectorisation comme problème inverse

Vectoriser un tuple $\vec S$, c'est trouver un $V$ tel que $φ(V) = \vec S$, avec
$\#V$ petit. Une solution existe toujours : ι, en largeur 1. L'uniformité donne
la condition de regroupement.

::: proposition [Condition de regroupement]
Une classe $(s_1, …, s_n)$ de nœuds scalaires peut former **un seul** nœud
vectoriel $⋆(V_1, …, V_a)$ si et seulement si tous les $s_j$ ont la même tête
⋆. Les arguments en position $p$, $(\mathsf{arg}_p(s_1), …, \mathsf{arg}_p(s_n))$,
doivent alors être exprimables à leur tour :

- par une autre classe ;
- par une réindexation ou une concaténation de classes ;
- par des feuilles.

Les feuilles se regroupent toujours, quelles que soient leurs données : $\vec k$
et $\mathtt{I}[\vec c]$ absorbent toute hétérogénéité de valeurs.
:::

C'est exactement ce que cherchent après coup les familles du compilateur
(`generator/families.hh`) : des sous-arbres de même forme abstraite, dont les
« trous » sont des données.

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
&(L_6) & \vec k[π] &= (k_{π(1)}, …, k_{π(m)}), \qquad \mathtt{I}[\vec c][π] = \mathtt{I}[\vec c ∘ π]
\end{aligned}
```

Dans $(L_3)$, $\mathrm{inj}_1$ et $\mathrm{inj}_2$ sont les injections
canoniques de $[|V_1|]$ et $[|V_2|]$ dans $[|V_1| + |V_2|]$.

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

# Questions ouvertes

## Groupes récursifs

- Faut-il pouvoir *scinder* un groupe dont la définition est $V_1 ‖ V_2$ quand
  $V_1$ ne dépend pas de la seconde moitié ?
- Faut-il fusionner deux groupes de même forme ? C'est l'analogue de $(L_5)$
  pour les symboles.

## Construction depuis les boîtes

Il faudrait une propagation vectorielle, qui produise directement des termes de
𝕍. Voici un premier rapprochement, à préciser :

| construction | traduction |
| :--- | :--- |
| `,` | ‖ |
| `:` | substitution |
| `<:` | $[π]$ non injective |
| `:>` | ${+}(V[π_1], …, V[π_r])$, uniforme |
| `~` | symbole $X$ |
| `par(i,n,e(i))` | concaténation de $n$ termes, puis fusion par $(L_5)$ ; ou directement un $\vec k$ si $i$ n'intervient que comme donnée |

## Types

Le type d'un terme de largeur $n$ est un vecteur de $n$ types simples. Il en
faut une représentation compacte, uniforme par blocs, pour ne pas réintroduire
un coût en $O(n)$. La même question se pose pour les intervalles.

## Constructions laissées de côté

Horloges (↓, ↑), éléments d'interface (des feuilles à données, comme $\vec k$),
tables, fonctions étrangères.
