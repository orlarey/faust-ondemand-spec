---
title: Les horloges de Faust
subtitle: Spécification, brouillon v52
author: Yann Orlarey
date: 15 novembre 2026
document-style: article-a4
language: fr
---

::: toc+
- **Objet et statut** — ce que le document définit, et sa suite.
- **Les repères temporels** — du monorate aux horloges.
- **Parent et cadence** — ce qui définit une horloge.
  - **Les cadences constantes** — ce que désigne un nombre écrit à la place d'une cadence.
  - **La construction p · r** — normalisée : la cadence 1 est neutre.
- **L'horloge racine** — l'horloge qui est son propre parent, de cadence 1.
- **La remontée** — convertir le temps du parent en temps de l'enfant, et inversement.
- **Sélection et subdivision** — les deux cas remarquables.
- **Les étapes du programme** — les tables, puis les blocs.
- **Les ancêtres** — la chaîne d'une horloge, et l'arbre des horloges.
- **Parenté avec les langages synchrones** — ce qui est repris.
- **Décisions** — ce qui est pris.
:::

# Objet et statut

Ce document définit les horloges qui serviront de base à `ondemand`, `upsampling` et `downsampling` sur la lignée `master-dev-certification`. Il ne parle que du temps : tout y est construit sur les entiers, sans signaux. Il décrit l'organisation du temps ; la causalité des calculs, elle, relève des règles sur les signaux. Sa suite, `clocked-signals.md`, pose les signaux sur ces horloges.

Décision du 13 novembre : on spécifie, on n'implémente pas. L'implémentation ne commencera qu'après la bascule de `master-dev` sur la branche de certification. Le but de la spécification est d'être simple, régulière, et de proposer les bonnes abstractions.

La marque **[D]** signale une décision prise.

Sources : `spec.md` (ondemand v5), dont il reprend la convention sur le temps, les documents Expressive E, les slides IFC-24.

# Les repères temporels

Dans la version monorate de Faust, la question du temps ne se pose pas : tous les calculs audio sont faits à chaque échantillon. Un signal a une valeur par échantillon, et l'instant t d'un signal est aussi l'instant t de tous les autres.

Avec `ondemand`, `upsampling` et `downsampling`, ce n'est plus vrai. Un calcul peut n'être fait qu'à certains échantillons, quand on le demande, ou au contraire plusieurs fois pendant le même échantillon. Il faut donc un moyen de dire à quels instants un calcul est fait. C'est le rôle de l'**horloge**.

Une horloge est un **repère temporel**. À l'intérieur d'un repère, le temps reste aussi simple qu'en monorate : c'est une suite d'**instants** numérotés par les entiers, où les calculs commencent à l'instant 0. Mais chaque repère a son propre temps : l'instant 5 de l'un et l'instant 5 d'un autre n'ont a priori aucun rapport. Ce qui est nouveau, c'est donc qu'il y a plusieurs repères, et qu'il faut pouvoir passer de l'un à l'autre.

Les repères ne sont pas indépendants : ils s'emboîtent. Une zone de calcul, le corps d'un `ondemand` par exemple, a son propre repère. Ce repère est lui-même placé dans celui du programme qui l'entoure, qui peut à son tour être placé dans un autre, et ainsi de suite. Les repères forment une **hiérarchie**, où chacun a un parent. À sa racine se trouve un repère unique, sur lequel tous les autres sont construits.

On passe toujours d'un repère à son parent. Il suffit pour cela de savoir combien d'instants du repère ont lieu pendant chaque instant du parent : un seul ou aucun pour un `ondemand` ou un `downsampling`, plusieurs pour un `upsampling`. On en déduit, pour chaque instant du repère, l'instant du parent pendant lequel il a lieu. De proche en proche, on remonte ainsi de n'importe quel repère jusqu'à ceux qui le contiennent.

La section « Les étapes du programme » dit quelles horloges a un programme Faust, et ce qui occupe les instants de la première : les tables, puis les blocs.

# Parent et cadence

Une horloge est donnée par deux choses : le repère dans lequel elle est placée, qui est son horloge parente, et le nombre de ses instants qui ont lieu pendant chaque instant de celle-ci, qui est sa cadence.

::: definition [Horloge]
Les instants d'une **horloge** sont numérotés par des entiers, comme le temps de Faust. Elle commence à l'instant 0 : ses instants 0, 1, 2, etc. sont ceux où elle tourne, et ses instants négatifs ceux d'avant son démarrage, où il ne se passe rien. Si elle tourne indéfiniment, son temps est ℤ. Si elle n'a qu'un nombre fini d'instants, son temps s'arrête au dernier : il n'y a pas d'instant après. **[D]**

Toute horloge c a :

- un **parent**, parent(c), qui est une horloge ;
- une **cadence**, cadence(c), qui donne un entier positif ou nul à chaque instant de son parent : cadence(c)(t) est le nombre d'instants de c qui ont lieu pendant l'instant t de parent(c). Elle vaut 0 aux instants négatifs du parent, avant qu'il ait commencé.
:::

Deux horloges sont **égales** quand elles ont le même parent et la même cadence. Ce document est le modèle mathématique : les cadences y sont comparées comme des fonctions. Dans le compilateur, où une cadence est un signal, seules sont utilisées les égalités que l'on reconnaît à l'identité des arbres après mise en forme normale ; c'est l'objet de `clocked-signals.md`. Deux arbres différents peuvent désigner la même fonction : le compilateur y voit alors deux horloges, qui ont les mêmes instants. De même, `clocked-signals.md` donne à l'horloge d'une région son occurrence, le lieu dont elle est l'horloge : deux régions de même parent et de même cadence y ont deux horloges, qui ont les mêmes instants. Ce document ne parle que des instants, et ne les distingue pas.

## Les cadences constantes

Une cadence vaut 0 aux instants négatifs du parent : elle ne peut donc pas être à la fois constante et non nulle sur tout son temps. Quand on écrit un nombre N à la place d'une cadence, comme dans p · 1, p · 0 ou **S** · 4, il désigne la cadence qui vaut N à chaque instant où le parent tourne, et 0 avant son démarrage.

## La construction p · r

On construit une horloge à partir d'une horloge p et d'une cadence r sur p ; on note p · r le résultat.

**[D] La cadence 1 est neutre.** Une horloge de cadence 1 aurait exactement un instant pendant chaque instant de son parent : elle ne s'en distinguerait pas. Ce n'est donc pas une nouvelle horloge :

```math
p · 1 = p \qquad\text{pour toute horloge } p
```

Pour toute autre cadence, p · r est l'horloge dont le parent est p et la cadence r :

```math
\mathit{parent}(p · r) = p \qquad \mathit{cadence}(p · r) = r \qquad\text{si } r ≠ 1
```

La construction est donc normalisée : une dérivation de cadence 1 disparaît, et les fonctions parent et cadence décrivent l'horloge obtenue. Toute horloge s'écrit c = parent(c) · cadence(c).

# L'horloge racine

Toute horloge est construite sur une autre, son parent. Il en faut donc une première pour amorcer le système : une horloge sur laquelle toutes les autres sont construites. Pour que la définition précédente s'applique aussi à elle, sans cas particulier, on en fait son propre parent. Sa cadence est alors la cadence neutre.

::: definition [Horloge racine]
L'**horloge racine**, notée ⊤, est l'horloge qui est son propre parent. Sa cadence vaut donc 1 à chaque instant où elle tourne :

```math
\mathit{parent}(⊤) = ⊤ \qquad \mathit{cadence}(⊤) = 1
```

On demande que toute horloge atteigne ⊤ en un nombre fini de passages au parent : il n'y a ni chaîne infinie de parents, ni cycle autre que la boucle de la racine sur elle-même.
:::

La fonction parent est ainsi définie partout, et l'horloge racine en est le seul point fixe : c'est la convention de la racine d'un système de fichiers, qui est son propre répertoire parent. C'est aussi la seule horloge dont la cadence est 1. L'égalité ⊤ = ⊤ · 1, elle, n'a rien de propre à la racine : c'est la loi p · 1 = p, vraie de toute horloge.

Le temps de l'horloge racine n'est pas déduit d'un autre : il est donné, et c'est l'hôte du programme qui le fait avancer.

Le nombre de passages au parent qu'il faut pour atteindre ⊤ est la **profondeur** de l'horloge. Une horloge de profondeur m s'écrit ⊤ · r₁ · r₂ · … · rₘ, aucune de ces cadences n'étant la cadence 1 : elle est déterminée par la suite de ses cadences.

# La remontée

La cadence d'une horloge dit combien d'instants ont lieu pendant chaque instant de son parent.

Il est donc facile de convertir le temps du parent en temps de l'enfant : il suffit d'additionner. Soit c une horloge, p son parent et r sa cadence. À la fin de l'instant t de p, le nombre d'instants de c qui ont eu lieu est

```math
\mathit{fait}(t) = r(0) + r(1) + … + r(t)
```

Avant l'instant 0 de p, la cadence vaut 0, et fait(t) aussi.

L'**instant courant** de c, à la fin de l'instant t de son parent, est donc fait(t) − 1 : c'est le dernier instant de c qui a eu lieu. Tant que la cadence est restée nulle, fait(t) vaut 0 et l'horloge en est à l'instant −1, le dernier avant son démarrage : elle n'a pas encore commencé à tourner. **[D]**

Avec cette fonction, on trouve la conversion inverse : à quel instant du parent correspond un instant de l'enfant.

::: definition [Remontée]
La **remontée** π de c associe à chaque instant n où c tourne l'instant de son parent pendant lequel il a lieu : π(n) est le plus petit t tel que fait(t) > n.
:::

La remontée est croissante. La cadence et la remontée disent la même chose : r(t) est le nombre d'instants n tels que π(n) = t.

Un premier exemple, avec la cadence 1, 0, 3, 1 :

```
instant t de l'horloge parente p :   0     1     2           3
cadence r(t) de l'horloge c      :   1     0     3           1
fait(t)                          :   1     1     4           5
instant courant de c             :   0     0     3           4
instants n de l'horloge c        :   0           1  2  3     4
remontée π(n)                    :   0           2  2  2     3
```

Pendant l'instant 1 du parent il ne se passe rien. Pendant l'instant 2 ont lieu trois instants de l'horloge.

Un second exemple, où la cadence commence par 0 :

```
instant t de l'horloge parente p :   0     1     2     3
cadence r(t) de l'horloge c      :   0     0     1     2
fait(t)                          :   0     0     1     3
instant courant de c             :  −1    −1     0     2
instants n de l'horloge c        :               0     1  2
remontée π(n)                    :               2     3  3
```

Pendant les deux premiers instants du parent, l'horloge n'a pas commencé : elle en est à l'instant −1. Son instant 0 a lieu pendant l'instant 2 du parent : rien n'oblige une horloge à commencer en même temps que son parent. Un `ondemand` qui n'a pas encore reçu de demande est dans cette situation.

Pour l'horloge racine, la cadence vaut 1 à chaque instant où elle tourne : fait(t) = t + 1 à ces instants, et la remontée est l'identité. La définition générale s'applique donc aussi à ⊤, sans cas particulier.

Une horloge tourne pendant autant d'instants que la somme de sa cadence sur tous les instants de son parent. Si cette somme est infinie, elle tourne à tous les instants de ℕ. Si elle est finie, elle ne tourne que pendant un début de ℕ : elle n'a pas d'autre instant où elle tourne, et la remontée n'est définie que sur ceux-là. C'est le cas quand la cadence est nulle à partir d'un certain instant, ou quand le parent n'a lui-même qu'un nombre fini d'instants.

# Sélection et subdivision

Deux sortes de cadences sont remarquables.

Sélection
:   La cadence ne vaut jamais plus de 1. Il n'y a jamais deux instants pendant le même instant du parent : la remontée est strictement croissante.

Subdivision
:   La cadence vaut au moins 1 à chaque instant où le parent tourne. Il se passe quelque chose pendant chacun de ces instants : la remontée les atteint tous.

L'horloge d'un `ondemand` ou d'un `downsampling` est une sélection ; celle d'un `upsampling` est une subdivision. Dans les deux exemples de la section précédente, la cadence n'est ni l'une ni l'autre. Celle de l'horloge racine est les deux à la fois.

La cadence 1 est à la fois une sélection et une subdivision. Avec elle, fait(t) = t + 1 tant que p tourne, et la remontée est l'identité : on retrouve que p · 1 a les mêmes instants que p, et n'est autre que p.

# Les étapes du programme

Les instants où tourne l'horloge racine sont les **étapes** du programme : d'abord une étape par table à remplir, puis une étape par bloc. **[D]**

Prenons un programme qui a deux tables. La première à être calculée, T₁, a L₁ valeurs. La seconde, T₂, en a L₂, et doit être calculée après la première. Viennent ensuite les blocs : chaque appel de la méthode `compute` en traite un, de taille B₀, puis B₁, etc. On note aussi T₁ et T₂ les horloges des deux tables, et **S** celle des échantillons.

```
étape t de l'horloge racine :   0     1     2     3     4    …
ce que l'on y calcule       :   T₁    T₂    bloc  bloc  bloc
cadence de T₁               :   L₁    0     0     0     0    …
cadence de T₂               :   0     L₂    0     0     0    …
cadence de S                :   0     0     B₀    B₁    B₂   …
```

Ces trois horloges ont l'horloge racine pour parent, et ne diffèrent que par leur cadence :

- celle de T₁ a pour cadence L₁, puis 0 indéfiniment : ses L₁ instants ont tous lieu pendant l'étape 0 ;
- celle de T₂ a pour cadence 0, puis L₂, puis 0 indéfiniment : ses L₂ instants ont tous lieu pendant l'étape 1, quand T₁ est remplie ;
- celle des échantillons, **S**, a pour cadence 0, 0, B₀, B₁, etc. Pendant les étapes des tables elle n'a pas commencé, et elle en est à l'instant −1 ; elle a ensuite, pendant chaque étape, autant d'instants que le bloc a d'échantillons.

Ces horloges de profondeur 1 sont les **repères de base** :

| Repère de base | Sa cadence | Ses instants |
| :--- | :--- | :--- |
| une table | sa taille pendant l'étape de la table, 0 ailleurs | autant que la table a de valeurs |
| les échantillons, **S** | 0 pendant les étapes des tables, puis la taille de chaque bloc | autant que la somme des tailles des blocs |

**[D]** Les blocs ne sont pas une horloge à part : ce sont des instants de l'horloge racine, que **S** découpe en échantillons.

Le premier échantillon n'a donc pas lieu pendant une étape d'initialisation : il a lieu pendant l'étape du premier bloc.

Sous chaque repère de base, on construit des **régions** par la même construction p · r : ce sont les horloges dont le parent est un repère de base ou une autre région, celles que créent `ondemand`, `upsampling` et `downsampling`. Rien ne distingue donc l'initialisation, faite pendant les étapes des tables, de l'exécution, faite pendant celles des blocs : une région se construit de la même façon sous l'horloge d'une table et sous celle des échantillons.

# Les ancêtres

Les **ancêtres** d'une horloge c sont c, parent(c), parent(parent(c)), et ainsi de suite jusqu'à ⊤ : ils forment une chaîne, d'elle jusqu'à l'horloge racine. On note c ≤ a quand a est un ancêtre de c : c est construite sur a, et chacun de ses instants a lieu pendant un instant de a. **[D]**

Pour remonter d'une horloge c à l'un de ses ancêtres a, on compose les remontées successives. On note π(c → a) cette remontée composée ; π(c → c) est l'identité.

Deux horloges quelconques ont toujours un plus proche ancêtre commun : ⊤ est l'ancêtre de toutes, et la chaîne des ancêtres d'une horloge est finie. Si l'une des deux est l'ancêtre de l'autre, elles sont **compatibles**. Sinon elles sont **incompatibles** : ce que l'on calcule sur l'une et sur l'autre ne peut se rencontrer qu'après être remonté jusqu'à cet ancêtre commun.

La compatibilité est une relation de parenté, non de coïncidence. Des instants de deux horloges incompatibles peuvent avoir lieu pendant le même instant d'un ancêtre commun : cela ne les rend pas compatibles, puisque aucune des deux n'est construite sur l'autre.

Pour l'ordre ≤, l'horloge racine est le plus grand élément : toutes les horloges sont construites sur elle. Les horloges forment un **arbre**, dont elle est la racine.

**[D] Il n'y a pas de plus petit élément.** Deux horloges compatibles ont une plus profonde ; deux horloges incompatibles n'ont rien en dessous d'elles deux. Un calcul dont les arguments sont sur des horloges incompatibles ne peut donc être placé sur aucune horloge, et les règles d'horloge de `clocked-signals.md` le refusent.

Une horloge p · 0, de cadence toujours nulle, n'a rien de particulier dans cet arbre : elle a son parent, et ne tourne jamais.

Voici l'arbre des horloges d'un programme :

```mermaid
flowchart TD
  R["⊤<br>l'horloge racine<br>une étape par table, puis une par bloc"]
  T1["T₁<br>les instants d'une table"]
  T2["T₂<br>les instants d'une autre table"]
  S["S<br>les échantillons de chaque bloc"]
  A["S · h<br>un ondemand"]
  B["S · 4<br>un upsampling"]
  C["S · h · 2<br>un upsampling dans l'ondemand"]
  R --> T1
  R --> T2
  R --> S
  S --> A
  S --> B
  A --> C
```

Le dessin place la racine en haut : chaque flèche descend d'une horloge à une horloge construite sur elle. Ce sont les horloges du programme de la section précédente, auquel on ajoute un `ondemand`, dont la cadence est la demande h, un `upsampling` par 4, et un `upsampling` par 2 placé dans l'`ondemand`.

Quelques exemples lus sur ce dessin :

| Horloges | Relation | Plus proche ancêtre commun | La plus profonde |
| :--- | :--- | :--- | :--- |
| **S** et **S** · h · 2 | compatibles : **S** · h · 2 ≤ **S** | **S** | **S** · h · 2 |
| ⊤ et T₂ | compatibles : T₂ ≤ ⊤ | ⊤ | T₂ |
| **S** · h et **S** · 4 | incompatibles | **S** | aucune |
| T₁ et **S** · h · 2 | incompatibles | ⊤ | aucune |

# Parenté avec les langages synchrones

Ces horloges décrivent une exécution synchrone et causale, et elles reprennent des notions établies.

- Dans Lustre et Lucid Synchrone, un flot est une suite de valeurs et une horloge est un type, `base` ou `ck on c`. Notre p · r est la même construction, avec une cadence entière au lieu d'un booléen. Voir les [notes de cours de M. Pouzet sur le calcul d'horloges](https://www.di.ens.fr/~pouzet/cours/mpri/cours6/clock-calculus.pdf).
- L'égalité des horloges y est structurelle ; c'est aussi le choix de `clocked-signals.md`.
- Les domaines réactifs de ReactiveML créent une échelle de temps plus rapide en subdivisant un instant du parent, et leurs instants locaux sont inobservables de l'extérieur. C'est notre subdivision. Voir [Time Refinement in a Functional Synchronous Language](https://www.di.ens.fr/~pouzet/bib/scp15.pdf).

# Décisions

- Les instants d'une horloge sont numérotés par des entiers, comme le temps de Faust. Elle commence à l'instant 0 et tourne pendant ℕ ou un début de ℕ ; ses instants négatifs sont ceux d'avant son démarrage. Une horloge finie n'a pas d'instant après le dernier.
- Une horloge a un parent et une cadence ; l'horloge racine est son propre parent.
- La construction p · r est normalisée : la cadence 1 est neutre, p · 1 = p pour toute horloge p, et parent et cadence ne sont lus sur p · r que si r n'est pas la cadence 1. L'horloge racine est la seule dont la cadence est 1.
- Un nombre écrit à la place d'une cadence désigne la cadence qui a cette valeur à chaque instant où le parent tourne, et 0 avant son démarrage.
- Dans le modèle, les cadences sont comparées comme des fonctions ; le compilateur ne reconnaît que les égalités d'arbres après mise en forme normale.
- L'instant courant d'une horloge est le dernier de ses instants qui a eu lieu. Tant qu'elle n'a pas commencé, elle en est à l'instant −1.
- L'horloge racine a pour instants les étapes du programme : une par table, puis une par bloc. Les blocs ne sont pas une horloge à part.
- L'ordre sur les horloges se note c ≤ a quand a est un ancêtre de c. Les horloges forment un arbre, dont l'horloge racine ⊤ est le plus grand élément.
- Il n'y a pas de plus petit élément : deux horloges incompatibles n'ont rien en dessous d'elles deux. Une horloge p · 0 est une horloge ordinaire, qui ne tourne jamais.
- Spécifier d'abord ; implémenter après la bascule de `master-dev`.
