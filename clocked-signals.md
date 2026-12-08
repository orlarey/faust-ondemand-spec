---
title: Les signaux à horloge de Faust
subtitle: Spécification, brouillon v77
author: Yann Orlarey
date: 30 novembre 2026
document-style: article-a4
language: fr
---

::: toc+
- **Objet et statut** — ce que le document spécifie, et ce qu'il reprend de `clocks.md`.
- **Les signaux** — poser les valeurs sur les repères.
  - **Un signal et son horloge** — une valeur par instant.
  - **Voir un signal depuis un repère descendant** — composer avec la remontée.
  - **Sortir un signal vers le repère parent** — la dernière valeur calculée.
  - **La cadence est un signal** — refermer la boucle entre horloges et signaux.
- **La sémantique** — le crochet indicé par un repère, et ses règles.
- **La propagation** — la traduction des circuits en signaux, où naissent les horloges.
  - **L'horloge courante** — le paramètre que la propagation transporte.
  - **Les règles de propagation** — qui ignore l'horloge courante, qui la transmet, qui la reçoit.
  - **Les trois primitives du langage** — ondemand, upsampling, downsampling.
  - **La règle de la région** — elle prolonge l'horloge courante.
  - **Ce que la propagation garantit** — un invariant, que les règles d'horloge vérifient.
  - **Un retard dans chaque région** — le même exemple déroulé trois fois.
- **Les tables** — l'initialisation comme suite d'instants de l'horloge racine.
  - **Une table et son repère** — un temps par table, identifié par son circuit.
  - **Une construction qui reçoit des circuits** — la table comparée à un ondemand.
  - **Les quatre opérations** — Gen, ROTbl, WRTbl, RDTbl.
  - **La règle de la table** — elle repart de l'horloge racine.
  - **La table en lecture-écriture** — son état appartient à son contexte.
  - **La sémantique des tables** — une équation pour chacune des quatre opérations.
  - **La fréquence vue par un générateur** — celle de la région où la table est écrite.
  - **Ce qu'un générateur peut capturer** — les signaux de l'horloge racine, et eux seuls.
  - **L'initialisation comme un tout** — l'ensemble ordonné des tables, sous un parent commun.
  - **Un slider dans un générateur** — sa valeur par défaut.
- **L'entrelacement** — la primitive interleaved, pour le traitement par trames.
  - **La primitive** — un circuit exécuté une fois par trame.
  - **Détresser et tresser** — les deux opérations Unbraid et Braid.
  - **La règle de l'entrelacement** — la propagation.
  - **L'équivalence avec les autres opérations** — une définition, non une façon de compiler.
  - **Ce que la primitive ne règle pas** — le corps scalaire, les trames sans recouvrement.
- **Les règles d'horloge** — dire quelle horloge a le résultat d'une opération.
  - **Trois sortes d'opérations** — sans mémoire, à horloge, sortie.
  - **Les règles d'inférence** — deux jugements, onze règles.
  - **Règles de valeur** — ce que la sortie fait aux intervalles.
  - **Le domaine d'horizon** — une forme affine par repère, deux conversions.
  - **Une différence avec les langages synchrones** — la vue est implicite.
- **Lois** — les égalités que le compilateur peut appliquer.
- **Exemples** — le calcul déroulé à la main sur sept programmes.
- **La place dans l'approche algébrique** — l'horloge dans la signature.
  - **L'horloge dans la signature** — un opérande, pas une donnée.
  - **Les deux formes** — forme normale et forme de calcul.
  - **Les groupes récursifs** — ils ne portent pas d'horloge, et leur horloge n'est pas un point fixe.
- **Où le code est exécuté** — horloge d'un signal et horloge d'exécution.
  - **Les zones de calcul** — ranger les calculs dans des zones : l'ordonnancement, une zone par horloge, le rang comme vérification.
  - **Le mode vectoriel des régions** — les zones, le découpage en boucles, et le passage d'une zone à l'autre selon la cadence.
- **État de l'implémentation** — le prototype, son juge et ses tests.
- **Décisions et questions** — ce qui est pris, en attente, ouvert.
:::

# Objet et statut

Ce document pose les signaux de Faust sur les horloges définies dans `clocks.md`. Il donne leur sémantique, la propagation qui fait naître les horloges, le traitement des tables, les règles d'horloge et les lois, pour servir de base à `ondemand`, `upsampling`, `downsampling` et `interleaved` sur la lignée `master-dev-certification`.

Décision du 13 novembre : on spécifie, on n'implémente pas. L'implémentation ne commencera qu'après la bascule de `master-dev` sur la branche de certification. Le but de la spécification est d'être simple, régulière, et de proposer les bonnes abstractions.

Depuis le 28 novembre, un prototype accompagne la spécification, dans un dépôt à part (voir « État de l'implémentation ») : il sert à vérifier que ses abstractions tiennent jusqu'au code exécuté.

L'idée directrice : il n'y a pas de temps global. La sémantique de Faust garde sa forme ; son crochet reçoit seulement un indice, l'horloge d'où l'on regarde.

Il reprend de `clocks.md` les notions suivantes, qu'il rappelle au besoin :

| Notation | Sens |
| :--- | :--- |
| temps d'une horloge | des instants numérotés par des entiers ; elle commence à l'instant 0, ses instants négatifs sont ceux d'avant son démarrage, et une horloge finie n'en a pas après le dernier |
| p · r | l'horloge de parent p et de cadence r ; la cadence 1 est neutre : p · 1 = p |
| ⊤ | l'horloge racine, dont les instants sont les étapes du programme |
| repère de base | une horloge de profondeur 1, dont le parent est ⊤ : celle d'une table, ou celle des échantillons |
| **S** | l'horloge des échantillons |
| région | une horloge dérivée d'un repère de base ou d'une autre région |
| fait(t) | le nombre d'instants d'une horloge qui ont eu lieu à la fin de l'instant t de son parent |
| instant courant | fait(t) − 1 : le dernier instant de l'horloge qui a eu lieu ; −1 tant qu'elle n'a pas commencé |
| π(n), π(c → a) | la remontée, d'une horloge à son parent ou à l'un de ses ancêtres |
| ancêtre | les ancêtres de c sont c elle-même, son parent, et ainsi de suite jusqu'à ⊤ |
| c ≤ a | a est un ancêtre de c |
| compatibles, incompatibles | deux horloges dont l'une est l'ancêtre de l'autre, ou non ; des horloges compatibles ont une plus profonde |
| étape | un instant de l'horloge racine : le remplissage d'une table, ou un bloc |
| sélection, subdivision | une cadence qui ne dépasse jamais 1 ; une cadence qui vaut au moins 1 à chaque instant où le parent tourne |

Les lettres gardent le même sens d'un bout à l'autre du document :

| Lettres | Sens |
| :--- | :--- |
| c | une horloge ; dans les lois et les exemples, celle de la région étudiée |
| p, a | une horloge parente ; un ancêtre |
| k | l'horloge courante de la propagation |
| **S**, T | l'horloge des échantillons ; celle d'une table |
| r, h | une cadence ; la demande d'un `ondemand` |
| N | le facteur constant d'un `upsampling` ou d'un `downsampling` |
| L | la taille d'une table |
| t, n | un instant de l'horloge parente ; un instant de l'horloge elle-même |
| x, y, s | des signaux ; y est calculé dans une région |
| d | un retard |
| u, v | un slider ; une constante |
| w, x, i | pour une table : l'indice d'écriture, la valeur écrite, l'indice de lecture |
| C, G, g | un circuit ; le générateur d'une table ; le signal de ce générateur |
| W | un groupe récursif |

Deux exceptions, dites sur place : le chapitre « L'entrelacement » et l'exemple « Aiguillage » ont quelques lettres à eux, et dans le chapitre sur l'approche algébrique `T` est le paramètre de type de la signature.

Les marques **[D]** signalent une décision prise, **[P]** une proposition.

Sources : `clocks.md`, `spec.md` (ondemand v5), les documents Expressive E, les slides IFC-24, et dans `faust-migration` : `FAUSTALGEBRA.md`, `LES-ALGEBRES-DE-TRANSFORMATION.md`, `ATTRIBUTES.md`, `FIXPOINT-SPEC.md`, `HORIZON.md`, `LA-FORME-DE-CALCUL.md`.

# Les signaux

## Un signal et son horloge

::: definition [Signal]
Un **signal** d'horloge c est une fonction qui donne une valeur réelle à chaque instant de c. Le signal d'une table fait exception : sa valeur est un tableau, qui a autant de valeurs que la table (voir « La sémantique des tables »).
:::

- Une constante est un signal de l'horloge racine, qui prend la même valeur à chaque étape.
- Un slider est un signal de l'horloge racine : une valeur par étape. Pendant les étapes des tables il vaut sa valeur par défaut ; pendant l'étape d'un bloc, la valeur réglée pour ce bloc. **[D]**
- Une entrée audio est un signal d'horloge **S** : une valeur par échantillon.

**[D]** Aucune opération qui compte le temps, ce que l'on appellera plus loin une opération à horloge, n'est écrite sur l'horloge racine. `process` est traduit dans le repère des échantillons, chaque générateur dans le repère de sa table. L'horloge racine ne porte que des signaux qui ne comptent pas le temps : les constantes, les sliders, les cadences des repères de base, les tables une fois remplies, et ce que l'on en calcule sans mémoire.

## Voir un signal depuis un repère descendant

Un signal est visible dans tous les repères qui descendent du sien : il suffit de remonter.

::: definition [Vue]
Soit x un signal d'horloge a, et c une horloge dont a est un ancêtre. La **vue** de x depuis c est le signal d'horloge c qui vaut, à l'instant n, la valeur de x à l'instant π(c → a)(n).
:::

C'est une simple composition. Elle ne demande aucune opération dans le programme :

- une constante, vue de n'importe où, vaut toujours la même chose ;
- un slider vu de **S** garde la valeur de son bloc pendant tous les échantillons du bloc ;
- un slider vu du générateur d'une table y vaut sa valeur par défaut, à tous les instants ;
- une entrée audio vue d'un `ondemand` y prend la valeur qu'elle a aux échantillons où la demande est faite ;
- une entrée audio vue d'un `upsampling` par N y garde sa valeur pendant N instants.

Depuis une subdivision, on voit toutes les valeurs du signal, chacune répétée. Depuis une sélection, on ne voit que certaines d'entre elles.

**[D] Aucune valeur n'est insérée.** Une entrée vue d'un `upsampling` est répétée : il n'y a pas d'insertion de zéros. C'est la règle de vue, sans cas particulier pour la subdivision. L'implémentation précédente d'`upsampling` insérait des zéros entre les valeurs. Ce comportement s'écrit dans le corps de la région, en multipliant l'entrée par un signal qui vaut 1 à l'un des N instants et 0 aux autres ; l'inverse, retrouver la valeur maintenue à partir de l'entrée à zéros, demanderait une mémoire.

## Sortir un signal vers le repère parent

Dans l'autre sens, il n'y a pas de fonction : pendant un instant du parent, une horloge peut avoir plusieurs instants, ou aucun. Sortir un signal demande donc de choisir une valeur. C'est l'opération explicite qui relie deux repères ; les tables en auront une variante, qui garde toutes les valeurs, et l'entrelacement une autre, avec l'entrée qui lui répond.

::: definition [Sortie]
Soit c une horloge autre que l'horloge racine, p son parent, r sa cadence, et y un signal visible depuis c. La **sortie** `Up(c, y)` est le signal d'horloge p qui vaut, à l'instant t de p, la valeur de y à l'**instant courant** de c : le dernier de ses instants qui a eu lieu à la fin de t, c'est-à-dire l'instant fait(t) − 1. Tant que c n'a pas commencé, cet instant est −1, et la sortie vaut 0.
:::

La sortie a donc trois opérandes : l'horloge parente p, la cadence r, et le signal y. Les deux premiers sont réunis dans l'horloge c, dont ils sont le parent et la cadence ; on écrit aussi `Up(p · r, y)`.

La cadence d'une sortie n'est jamais la cadence 1. Comme p · 1 = p, l'écriture `Up(p · 1, y)` désignerait `Up(p, y)`, la sortie de p vers son propre parent, et non le signal y. Une région de cadence 1 n'a pas de sortie : ce n'est pas une région (voir « La règle de la région »). **[D]**

La cadence est un véritable argument de la sortie : pour calculer `Up(p · r, y)` à l'instant t, il faut avoir calculé r jusqu'à t. La sortie **consulte** r, au sens de `ATTRIBUTES.md`, et en dépend dans le graphe des calculs.

Pour une sélection, la sortie maintient la valeur entre deux instants de p · r. Pour une subdivision, elle rend la dernière valeur de chaque groupe : le résultat des itérations faites pendant l'instant du parent. **[D]**

C'est l'opération x ↑ h de la spec v5, dont h⁺(t) = fait(t) − 1 traduit le temps ; elle est étendue sans changement aux cadences supérieures à 1.

## La cadence est un signal

Une cadence donne un entier positif ou nul à chaque instant du parent, et vaut 0 avant l'instant 0 : c'est exactement un signal entier de l'horloge parente, qui comme tout signal est nul avant l'instant 0. Dans un programme, la cadence de p · r est un signal comme un autre, entier, positif ou nul, visible depuis le parent p. Les deux notions dépendent donc l'une de l'autre : un signal a une horloge, et une horloge a pour cadence un signal.

Plusieurs choses en découlent.

- **La cadence est calculée par le programme.** Elle peut être une constante (une région périodique), dépendre d'un contrôle, d'une entrée audio, ou de la sortie d'une autre région.
- **Elle a elle-même une horloge**, ancêtre de p, et se lit depuis p par la règle de vue. Une cadence constante est un signal de l'horloge racine.
- **Elle a une sémantique.** Le nombre d'instants faits se calcule avec le crochet : fait(t) est la somme des valeurs de la cadence, vue de p, aux instants 0 à t de p.
- **Elle peut dépendre de la région qu'elle commande**, à travers un retard : une région peut décider de sa prochaine demande. Elle ne peut pas en dépendre dans le même instant, ce serait un cycle sans retard.
- **Les cadences des repères de base sont des signaux aussi.** La longueur de chaque bloc, donnée par l'hôte, et la cadence de chaque table, donnée par le programme, sont des signaux de l'horloge racine.
- **Elle est transformée comme tout signal.** Une horloge contient ses cadences ; une transformation qui réécrit les signaux réécrit donc aussi les horloges. Cela vaut pour la forme normale ; la forme de calcul, elle, ne réécrit pas une cadence (voir « Les deux formes »).

**[D] Occurrence et égalité.** Une horloge dérivée par une région porte en plus son **occurrence** : le lieu dont elle est l'horloge, c'est-à-dire l'application de cette région à ses entrées, sous l'horloge courante. On note k ·ₒ r l'horloge de parent k, de cadence r et d'occurrence o. Deux horloges sont égales quand elles ont le même parent, le même signal de cadence et la même occurrence. Deux régions de même parent et de même cadence ont donc les mêmes instants, mais deux horloges : chacune calcule ses signaux en son lieu. La même région appliquée deux fois aux mêmes entrées est une seule occurrence, un seul calcul, comme toute expression de Faust. L'occurrence ne change aucune valeur : les instants d'une horloge, et donc fait et π, ne dépendent que de son parent et de sa cadence. Elle dit où le calcul est fait, et la section « Les zones de calcul » en tire les conséquences.

Le signal de cadence est comparé par identité d'arbre après mise en forme normale. C'est une approximation décidable de l'égalité des fonctions : deux cadences de même valeur mais d'arbres différents donnent deux horloges différentes. La forme normale applique la loi p · 1 = p quand la cadence est la constante 1. Une cadence qui vaudrait 1 partout sans être cette constante donne, pour le compilateur, une horloge distincte de p qui a les mêmes instants : les valeurs calculées sont les mêmes, seule la simplification est manquée. La cadence d'une table est comparée autrement, par la taille et le circuit de son générateur (voir « Une table et son repère »).

# La sémantique

La sémantique de Faust donne à chaque signal une fonction du temps. Ici le crochet reçoit un indice : ⟦s⟧ indicé par c est le signal s **vu du repère c**, et son argument est un instant de c. La sémantique habituelle est le cas où c est le repère des échantillons.

Avant l'instant 0
:   Tout signal, vu de n'importe quel repère, vaut 0 avant l'instant 0 de ce repère.

```math
⟦s⟧_c(n) = 0 \qquad \text{pour } n < 0
```

Constante
:   Elle vaut la même chose à tout instant positif ou nul de tout repère.

```math
⟦v⟧_c(n) = v \qquad \text{pour } n ≥ 0
```

Opération sans mémoire
:   Elle s'applique instant par instant.

```math
⟦⋆(x, y)⟧_c(n) = ⋆(⟦x⟧_c(n),\ ⟦y⟧_c(n)) \qquad \text{pour } n ≥ 0
```

Retard
:   C'est la formule habituelle, dans le repère p · r que porte le retard.

```math
⟦\mathsf{Delay}(p · r, x, d)⟧_{p · r}(n) = ⟦x⟧_{p · r}(n - ⟦d⟧_{p · r}(n)) \qquad \text{pour } n ≥ 0
```

Le retard d'un instant se note `Mem(c, x)` : c'est `Delay(c, x, 1)`.

Le retard `Prefix(c, x0, x)` est le même, mais sa première valeur est donnée : il vaut x0 à l'instant 0 de c, puis x à l'instant précédent.

```math
⟦\mathsf{Prefix}(c, x_0, x)⟧_c(0) = ⟦x_0⟧_c(0), \qquad ⟦\mathsf{Prefix}(c, x_0, x)⟧_c(n) = ⟦x⟧_c(n-1) \quad\text{pour } n ≥ 1
```

Vue
:   Un signal d'horloge a, regardé depuis un repère descendant c, se lit en remontant. La remontée se calcule avec les cadences qui séparent a de c.

```math
⟦s⟧_c(n) = ⟦s⟧_a(π(c → a)(n))
```

Sortie
:   La cadence r est un signal : fait(t) se calcule en la lisant dans p.

```math
⟦\mathsf{Up}(p · r, y)⟧_p(t) = ⟦y⟧_{p · r}(\mathit{fait}(t) - 1) \qquad (r ≠ 1)
\qquad\text{avec}\qquad
\mathit{fait}(t) = ⟦r⟧_p(0) + ⟦r⟧_p(1) + … + ⟦r⟧_p(t)
```

Seules les deux dernières règles sont nouvelles. Avec la sortie des tables, `Gen`, et les deux opérations de l'entrelacement, `Unbraid` et `Braid`, qui en sont des variantes données dans leurs chapitres, ce sont les seuls endroits où l'indice du crochet change, et les seuls où interviennent les cadences : la vue par la remontée, la sortie par le nombre d'instants faits.

Pour que la première règle soit cohérente avec la vue, on prolonge la remontée : un instant négatif d'un repère remonte sur un instant négatif de son parent. La sortie n'a pas besoin de cas particulier : tant que fait(t) = 0, elle lit y à l'instant −1, où tout signal vaut 0.

**Voir puis retarder n'est pas retarder puis voir.** Un retard d'horloge c, regardé depuis un repère plus profond, reste calculé dans c : c'est la règle de vue qui s'applique, pas celle du retard. L'horloge portée par le retard fixe le repère où l'on compte.

**Un slider retardé.** Dans `process`, `slider'` est `Mem(S, u)` : le slider u est sur l'horloge racine, le retard sur celle des échantillons. À l'échantillon n, le retard lit u à l'étape qui contient l'échantillon n − 1. Avec des blocs de 4 échantillons, u valant a puis b :

```
échantillon      n :  0  1  2  3  4  5  6  7
u vu de S          :  a  a  a  a  b  b  b  b
Mem(S, u)          :  0  a  a  a  a  b  b  b
```

C'est un retard d'un échantillon, non d'un bloc : l'horloge de l'argument dit où il est défini, l'horloge du retard dit où l'on compte.

# La propagation

Les horloges ne sont pas déduites après coup : elles naissent pendant la **propagation**, la traduction d'un circuit Faust en signaux. La propagation transporte une horloge courante et la donne à tout ce qui compte le temps.

## L'horloge courante

La traduction d'un circuit C reçoit, en plus de ses signaux d'entrée, une **horloge courante** k. On la note en indice. Ce crochet n'est pas celui de la sémantique : appliqué à un circuit, il rend des signaux ; celui de la sémantique, appliqué à un signal, rend une valeur.

```math
⟦C⟧_k(x_1, x_2, …) = (y_1, y_2, …)
```

`process` est propagé avec l'horloge des échantillons, **S** = ⊤ · count, où count est le signal de l'horloge racine qui vaut 0 pendant les étapes des tables, puis la longueur de chaque bloc.

## Les règles de propagation

Les circuits qui ne comptent pas le temps ignorent l'horloge courante.

```math
⟦v⟧_k() = (v) \qquad ⟦\_⟧_k(x) = (x) \qquad ⟦!⟧_k(x) = () \qquad ⟦⋆⟧_k(x, y) = (⋆(x, y))
```

Un slider se traduit par lui-même : c'est un signal de l'horloge racine, quelle que soit l'horloge courante.

Les compositions la transmettent, inchangée, à leurs deux branches.

```math
⟦A : B⟧_k(x) = ⟦B⟧_k(⟦A⟧_k(x)) \qquad ⟦A , B⟧_k(x, y) = (⟦A⟧_k(x),\ ⟦B⟧_k(y))
```

Il en va de même de `<:` et de `:>`.

Les circuits qui comptent le temps la reçoivent.

```math
⟦@⟧_k(x, d) = (\mathsf{Delay}(k, x, d)) \qquad ⟦'⟧_k(x) = (\mathsf{Mem}(k, x))
```

La composition récursive écrit sa boucle de retour avec l'horloge courante. Pour A ~ B, avec W le groupe récursif créé :

```math
⟦A \sim B⟧_k(x) = (y) \quad\text{où}\quad (z) = ⟦B⟧_k(\mathsf{Mem}(k, W)), \quad (y) = ⟦A⟧_k(z, x), \quad W := (y)
```

Un groupe récursif est donc créé sous une horloge courante connue : celle du `Mem` qui ferme sa boucle. On note `Proj(i, W)` la sortie numéro i du groupe W : ce sont ces projections que le circuit rend, et `Mem(k, W)` abrège les `Mem(k, Proj(i, W))`.

`prefix`, `waveform` et une fonction étrangère sans argument comptent le temps eux aussi : ils reçoivent l'horloge courante de la même façon.

## Les trois primitives du langage

| Primitive | Cadence | Nature | Fréquence vue à l'intérieur |
| :--- | :--- | :--- | :--- |
| `ondemand(C)(h)` | h, qui vaut 0 ou 1 | sélection | SR |
| `downsampling(C)(N)` | 1 un instant sur N, 0 sinon | sélection | SR / N |
| `upsampling(C)(N)` | N | subdivision | N · SR |

**[D] N est un signal constant** : sa valeur ne change pas pendant l'exécution. La cadence d'un `upsampling` est donc constante, celle d'un `downsampling` périodique. C'est ce qui donne un sens à la fréquence vue à l'intérieur, N · SR ou SR / N, et ce qui borne par N le coût d'un `upsampling`. Seule la demande h d'un `ondemand` varie. Avec N = 1, la cadence d'un `upsampling` ou d'un `downsampling` est la cadence 1 : ce n'est pas une région.

Ce sont trois vues de la même construction. `downsampling(C)(N)` est un `ondemand` dont la demande vaut 1 quand un compteur modulo N, écrit sur l'horloge courante, vaut 0. La fréquence d'échantillonnage appartient à la primitive, pas à l'horloge : la propagation transporte donc deux choses, l'horloge courante et la fréquence d'échantillonnage vue, et les règles écrites ici ne montrent que la première.

**[D] Une région du langage est une sélection ou une subdivision.** Le calcul définit aussi les cadences mixtes, tantôt nulles, tantôt supérieures à 1, et il en a besoin : celle d'une table et celle des échantillons le sont en général. Mais le langage n'en offre pas à l'utilisateur, pour trois raisons :

- les lois de la sélection et de la subdivision ne s'y appliquent pas ;
- la fréquence d'échantillonnage vue à l'intérieur n'y a pas de valeur ;
- le coût par instant du parent n'y est pas borné par l'écriture du programme.

Une cadence mixte s'écrit par emboîtement, une sélection dans une subdivision, avec une borne explicite N, constante :

```
c₁ = k · N               une subdivision de l'horloge courante k
j  = le numéro de l'instant de c₁, modulo N : il repart de 0 à chaque instant de k
c₂ = c₁ · (j < x)        une sélection de c₁
```

Ici x est un signal de k, qui donne le nombre d'exécutions voulu. Un circuit traduit sous c₂ s'exécute x fois pendant chaque instant de k, tant que x ≤ N. Dans le langage : `upsampling(ondemand(C)(j < x))(N)`, où le compteur j est écrit dans le corps de l'`upsampling`. Chaque niveau reste pur : les lois s'appliquent, la fréquence vue à chaque niveau est définie, et le coût est borné par N.

## La règle de la région

Le premier signal d'entrée donne la cadence, et le corps est propagé avec l'horloge courante prolongée par cette cadence. Pour `upsampling`, ce signal est la cadence r elle-même. Pour `ondemand`, r est ce signal h converti en entier, int(h) : la conversion ne change rien à une demande déjà entière, et permet d'écrire directement une demande flottante, comme un bouton. Pour `downsampling`, r vaut 1 quand le compteur modulo N que ce signal détermine vaut 0, et 0 sinon.

```math
⟦\mathsf{region}(C)⟧_k(r, x_1, x_2, …) = (\mathsf{Up}(k ·_o r, y_1), \mathsf{Up}(k ·_o r, y_2), …)
\quad\text{où}\quad (y_1, y_2, …) = ⟦C⟧_{k ·_o r}(x_1, x_2, …)
```

L'occurrence o est celle de cette application de la région : la propagation les numérote dans son ordre, qui est déterministe, et donne les mêmes signaux, et la même horloge, à la même application. Cette règle vaut pour une cadence r qui n'est pas la constante 1. Si elle l'est, k · r est k elle-même : il n'y a ni horloge nouvelle ni sortie, et le corps est propagé comme s'il n'était pas dans une région.

```math
⟦\mathsf{region}(C)⟧_k(1, x_1, x_2, …) = ⟦C⟧_k(x_1, x_2, …)
```

Dans le cas général, trois choses s'y passent :

1. la cadence r, un signal d'un ancêtre de k, et l'occurrence de la région forment la nouvelle horloge k ·ₒ r ;
2. le corps C est propagé avec cette horloge courante : tous ses retards la recevront ;
3. chaque sortie est ramenée sur l'horloge k par une sortie `Up`.

Les autres entrées passent telles quelles : elles sont sur une horloge ancêtre de k · r, donc visibles. Il en va de même des constantes, des sliders et des signaux extérieurs capturés.

La sortie d'une région est toujours un signal de l'horloge où la région est écrite. Deux régions voisines ne se lisent donc jamais directement. **[D]**

## Ce que la propagation garantit

L'invariant est le suivant : sous l'horloge courante k, tout signal lu au niveau de k a pour horloge un ancêtre de k, k comprise. Les signaux internes d'une région, d'horloge k · r, n'en sortent que par `Up`.

La règle de la région le préserve : elle prolonge k en k · r, et les ancêtres de k restent des ancêtres de k · r. Un signal capturé par le corps d'une région est donc toujours visible.

Une seconde règle change l'horloge courante, celle de la table. Elle ne la prolonge pas : elle repart de l'horloge racine. Elle est donnée au chapitre « Les tables », avec la seule erreur d'horloge que l'utilisateur puisse commettre.

La propagation applique les règles d'horloge données plus loin. Une fois qu'elle a réussi, leurs conditions de visibilité ne peuvent plus échouer : ces règles ne servent pas à trouver les horloges, elles vérifient ce que la propagation a construit, et ce que chaque transformation doit préserver. La preuve qu'une cadence est un entier positif ou nul est une autre obligation, traitée avec les règles.

## Un retard dans chaque région

Le même programme, `1@2`, plongé dans les trois régions. Hors de toute région, `Delay(S, 1, 2)` vaut 0, 0, puis 1. Dans une région d'horloge c, on note y = `Delay(c, 1, 2)` ; la sortie est `Up(c, y)`.

Dans un `ondemand` :

```
échantillon      t :  0  1  2  3  4  5  6  7  8  9
demande          h :  0  0  1  0  0  1  1  0  1  0
fait(t)            :  0  0  1  1  1  2  3  3  4  4
instants de c    n :        0        1  2     3
y vu de c          :        0        0  1     1
Up(c, y)           :  0  0  0  0  0  0  1  1  1  1
```

Dans un `upsampling` par 3 :

```
échantillon      t :  0        1        2
instants de c    n :  0  1  2  3  4  5  6  7  8
y vu de c          :  0  0  1  1  1  1  1  1  1
fait(t)            :  3        6        9
Up(c, y)           :  1        1        1
```

Dans un `downsampling` par 3 :

```
échantillon      t :  0  1  2  3  4  5  6  7  8  9
cadence          r :  1  0  0  1  0  0  1  0  0  1
fait(t)            :  1  1  1  2  2  2  3  3  3  4
instants de c    n :  0        1        2        3
y vu de c          :  0        0        1        1
Up(c, y)           :  0  0  0  0  0  0  1  1  1  1
```

Pour un retard d écrit dans la région, la sortie passe à 1 :

| Contexte | La sortie passe à 1 | Avec d = 2 |
| :--- | :--- | :--- |
| aucune région | à l'échantillon d | échantillon 2 |
| `ondemand` | à la demande numéro d + 1 | troisième demande |
| `upsampling` par N | à l'échantillon ⌊d / N⌋ | échantillon 0 |
| `downsampling` par N | à l'échantillon d × N | échantillon 6 |

Dans un `upsampling`, un retard plus court que le facteur est invisible de l'extérieur : il est absorbé par les itérations faites pendant l'échantillon.

# Les tables

## Une table et son repère

Le remplissage d'une table de taille L est le calcul d'un signal sur un repère de base qui a L instants, tous pendant une même étape de l'horloge racine. Le générateur y avance d'un pas par instant : « les L premiers instants d'un signal » se lit littéralement.

Chaque table a son propre repère. Deux raisons l'imposent : chaque générateur repart de son instant 0 et s'arrête à sa propre taille, et une table qui en lit une autre a besoin qu'elle soit complète. La taille ne suffit donc pas à identifier le repère : deux tables de même taille, dont l'une lit l'autre, occupent deux étapes.

**[D] L'horloge d'une table est identifiée par le circuit de la table** : sa taille L et son générateur G, pris comme circuit, avec les signaux qu'il capture. On note τ(L, G) sa cadence, et T = ⊤ · τ(L, G) son horloge. Tout cela est connu avant la propagation du générateur : l'horloge existe avant les signaux qu'elle sert à traduire.

L'**étape** de la table n'entre pas dans cette identité. C'est un attribut de l'horloge, calculé après coup (voir « L'initialisation comme un tout ») : une étape postérieure à celles des tables que le générateur lit. τ(L, G) est le signal de l'horloge racine qui vaut L pendant cette étape, et 0 ailleurs.

Deux conséquences :

- la même table écrite à deux endroits a le même circuit, donc la même horloge, donc la même traduction : elle est partagée par construction ;
- deux tables différentes ont deux horloges, même si elles ont la même taille. Une sous-expression commune à leurs générateurs, une rampe par exemple, est traduite deux fois, une fois sous chaque horloge. Le compilateur actuel fait de même : une classe par générateur.

Donner une seule horloge à des tables indépendantes de même taille serait une optimisation ; elle n'est pas introduite.

Le générateur d'une table est un programme comme un autre. Il peut contenir des régions :

```faust
gen = ondemand(P)(h) : upsampling(Q)(4);
process = rdtable(1024, gen, index);
```

```
⊤   étapes : la table, puis les blocs
├─ T              1024 instants pendant l'étape 0
│  ├─ T · h       l'ondemand du générateur
│  └─ T · 4       l'upsampling du générateur
└─ S              les échantillons
   └─ régions de process
```

## Une construction qui reçoit des circuits

Dans le compilateur actuel, `rdtable` est une primitive à trois signaux : quand la propagation l'atteint, le générateur a déjà été traduit. Avec des horloges, il l'aurait été sous l'horloge courante, et il serait le même arbre que le même circuit utilisé comme signal ordinaire : un même nœud aurait deux exécutions, dans deux boucles, avec deux états.

**[D] Une table est une construction qui reçoit des circuits.** Elle n'est pas une primitive qui reçoit des signaux : sa taille et son générateur sont ses paramètres, comme le corps d'un `ondemand`, et elle rend un circuit.

Les deux constructions ont les mêmes paramètres : la taille L, et le générateur G, un circuit sans entrée et à une sortie.

- `rdtable(L, G)` rend un circuit à une entrée, l'indice de lecture, et une sortie.
- `rwtable(L, G)` rend un circuit à trois entrées, l'indice d'écriture, la valeur écrite et l'indice de lecture, et une sortie.

L'écriture habituelle reste valable : appliquer des arguments à un circuit, c'est les brancher sur ses entrées. `rdtable(L, G, i)` se lit i : `rdtable(L, G)`, et `rwtable(L, G, w, x, i)` se lit (w, x, i) : `rwtable(L, G)`. Ce qui disparaît est la forme où la taille et le générateur arrivent eux-mêmes par des fils.

La table est ainsi traitée comme un `ondemand` de sa partie générative :

| | `ondemand(C)(h)` | table de taille L, générateur G |
| :--- | :--- | :--- |
| corps | un circuit, traduit sous une horloge dérivée | un circuit, traduit sous une horloge dérivée |
| horloge parente | l'horloge courante | l'horloge racine, toujours |
| cadence | h, un signal d'entrée | L pendant l'étape de la table, 0 ailleurs |
| entrées du corps | celles du circuit | aucune |
| sortie | `Up` : la dernière valeur | `Gen`, présentée ci-dessous : toutes les valeurs |

## Les quatre opérations

Une sortie `Up` ne garderait que la dernière des L valeurs. La table les garde toutes. Quatre opérations se partagent les rôles :

`Gen(T, g)`
:   La sortie qui collecte. g est le signal du générateur, sur le repère T de la table ; `Gen(T, g)` est le signal de l'horloge racine qui vaut, à partir de l'étape de la table, le tableau des L valeurs de g.

`ROTbl(L, gen)`
:   La table en lecture seule : ce tableau, qui ne change plus.

`WRTbl(k, L, gen, w, x)`
:   La table en lecture-écriture : une mémoire sur l'horloge k, qui part de ce tableau et reçoit les écritures.

`RDTbl(tbl, i)`
:   Une opération sans mémoire : indexer la table.

`Gen` est à la table ce que `Up` est à la région : `Up(p · r, y)` rend la dernière valeur, `Gen(⊤ · τ(L, G), g)` les rend toutes.

**[D]** Il n'y a pas de sortie qui collecte en dehors des tables, donc pas de primitive `vectorize`. Le traitement par trames passe par la primitive `interleaved`, dont l'entrée range une trame et dont la sortie la déroule (voir « L'entrelacement »).

Le compilateur a déjà les constructeurs `sigGen(g)`, `sigRDTbl(table, index)` et `sigWRTbl(size, gen, wi, ws)`. Ce dernier sert aujourd'hui aux deux tables, celle en lecture seule étant sa forme sans écriture. Le calcul leur donne deux noms, `ROTbl` et `WRTbl`, parce que ce sont deux opérations : la première est un signal de l'horloge racine, la seconde une mémoire sur l'horloge courante. `sigGen` et `sigWRTbl` gagnent une horloge.

La taille de la table est la valeur que prend sa cadence τ(L, G) pendant son étape : elle figure donc deux fois, dans τ(L, G) et dans l'argument L. Cette redondance vient du constructeur existant.

`ROTbl` ne porte pas d'horloge : ses deux arguments sont des signaux de l'horloge racine, elle en est donc un aussi.

## La règle de la table

**[D] Le générateur est traduit sous l'horloge de la table, qui dérive toujours de l'horloge racine**, quelle que soit l'horloge courante. La propagation le traduit directement sous cette horloge, T = ⊤ · τ(L, G) : il n'y a jamais d'horloge à changer après coup. Le générateur traduit devient `Gen(T, g)`.

Pour une table en lecture seule :

```math
⟦\mathsf{rdtable}(L, G)⟧_k(i) = (\mathsf{RDTbl}(\mathsf{ROTbl}(L, \mathsf{Gen}(T, g)),\ i))
\quad\text{où}\quad (g) = ⟦G⟧_T(), \quad T = ⊤ · τ(L, G)
```

Seul l'indice de lecture vient du contexte, et la lecture est une opération sans mémoire. Si la table est lue dans un `ondemand`, la table et son contenu sont donc calculés en dehors de la région.

Pour une table en lecture-écriture, les trois entrées viennent du contexte, et la table reçoit l'horloge courante, comme `@` et `'` la reçoivent :

```math
⟦\mathsf{rwtable}(L, G)⟧_k(w, x, i) = (\mathsf{RDTbl}(\mathsf{WRTbl}(k, L, \mathsf{Gen}(T, g), w, x),\ i))
\quad\text{où}\quad (g) = ⟦G⟧_T(), \quad T = ⊤ · τ(L, G)
```

La règle de la région et celle de la table sont les deux seules qui changent l'horloge courante. La région la prolonge ; le générateur d'une table repart de l'horloge racine.

## La table en lecture-écriture

Une table en lecture-écriture a un état : son contenu change au fil des écritures. Cet état appartient au contexte où elle est écrite. Deux `rwtable` identiques placées dans deux `ondemand` sont deux tables, comme deux retards identiques y sont deux retards : propagées sous deux horloges courantes différentes, elles donnent deux arbres, même si leurs trois entrées sont identiques. **[D]**

`WRTbl(k, L, gen, w, x)` réunit donc deux choses, d'horloges différentes :

- son **contenu initial**, `gen` = `Gen(T, g)` : un signal de l'horloge racine, le même arbre pour toutes les tables de cette taille et de ce générateur ;
- sa **mémoire**, qui part de ce contenu et reçoit les écritures : elle vit sur l'horloge k que porte l'opération.

Cette table est à son contenu initial ce que `Prefix(k, x0, x)` est à sa valeur de départ x0.

La table en lecture seule n'a pas de mémoire qui évolue : c'est pourquoi elle est une opération différente, `ROTbl`.

On pourrait croire l'écriture indépendante de l'horloge, puisque réécrire la même valeur au même index est sans effet. Ce n'est pas le cas. Dans un `ondemand`, la table n'est écrite qu'aux instants de la demande, avec les valeurs vues à ces instants : si la valeur écrite est un slider, la table garde celle de la dernière demande, non la valeur courante. Au niveau principal, en revanche, voir un slider depuis les échantillons ne perd rien, et l'on peut exécuter l'écriture une fois par bloc : c'est une optimisation, celle que fait aujourd'hui la variabilité.

## La sémantique des tables

La valeur d'un signal de table est un tableau de L valeurs ; là où un signal ordinaire vaut 0, il vaut le tableau nul. Les quatre opérations ont alors leur équation, comme `Delay` et `Up` ont la leur.

`Gen` suit la même définition que `Up`. `Up` garde la dernière des valeurs calculées ; `Gen` les garde toutes :

```math
⟦\mathsf{Gen}(T, g)⟧_⊤(t)[j] = ⟦g⟧_T(j) \quad\text{si } j < \mathit{fait}(t), \qquad 0 \quad\text{sinon}
```

Avant l'étape de la table, fait(t) = 0 et le tableau est nul. À partir de cette étape, fait(t) = L et le tableau est complet.

`ROTbl` ne change pas la valeur ; elle nomme l'objet table :

```math
⟦\mathsf{ROTbl}(L, \mathit{gen})⟧_⊤(t) = ⟦\mathit{gen}⟧_⊤(t)
```

`RDTbl` est une opération sans mémoire, appliquée instant par instant :

```math
⟦\mathsf{RDTbl}(\mathit{tbl}, i)⟧_c(n) = ⟦\mathit{tbl}⟧_c(n)\,[\,⟦i⟧_c(n)\,] \qquad\text{pour } n ≥ 0
```

`WRTbl` part du contenu initial I et applique une écriture par instant de son horloge k :

```math
⟦\mathsf{WRTbl}(k, L, \mathit{gen}, w, x)⟧_k(n) = \mathit{Tab}(n) \qquad\text{pour } n ≥ 0
```

```math
\mathit{Tab}(0) = I\,[\,⟦w⟧_k(0) ↦ ⟦x⟧_k(0)\,], \qquad \mathit{Tab}(n) = \mathit{Tab}(n-1)\,[\,⟦w⟧_k(n) ↦ ⟦x⟧_k(n)\,] \quad\text{pour } n ≥ 1
```

Le contenu initial I est le tableau `gen` vu depuis k à son premier instant ; l'étape de la table est alors passée, et le tableau est complet. La lecture d'un instant voit l'écriture du même instant : c'est le comportement du compilateur actuel, qui écrit dans la table puis la lit dans la même itération.

Les mémoires n'ont donc pas toutes le même contenu de départ : 0 pour `Mem`, x0 pour `Prefix`, le tableau `gen` pour `WRTbl`.

Un index de lecture ou d'écriture doit rester dans [0, L). C'est une obligation de certification, lue dans l'intervalle de l'index ; quand la preuve échoue, le compilateur sature l'index, comme il le fait aujourd'hui.

## La fréquence vue par un générateur

Le contenu d'une table est calculé en dehors de toute région, à l'initialisation : l'horloge dit **quand** il est calculé. La fréquence d'échantillonnage dit **quelle valeur a SR** là où l'expression est écrite, et elle appartient à la région. **[D]** Le générateur d'une table voit la fréquence de la région où la table est écrite.

La raison tient à ce qu'est une table. `rdtable(n, g, i)` donne accès aux n premiers instants du signal g, de manière absolue, là où un retard donne accès aux instants passés par rapport au présent. Le signal g dont on lit les premiers instants est un signal de la région, au même titre que les autres : il suit sa fréquence. Remplacer un calcul par sa tabulation, ce que fait `ba.tabulate`, ne change alors pas le programme : `rdtable(n, f(t), i)` vaut f(i). L'autre choix le changerait. Un passe-bas à un pôle de coupure 1000 Hz, placé dans `upsampling(…)(2)` et exécuté à 44 100 Hz, a un gain de 0,707 à 1000 Hz quand son coefficient est calculé directement, et le même quand il est lu dans une table dont le générateur voit 88 200 Hz ; avec un générateur qui verrait 44 100 Hz, sa coupure passerait à 2000 Hz environ, et son gain à 1000 Hz à 0,895.

Un contenu qui ne dépend pas de SR, une période de sinus pour un oscillateur à table, est le même dans toutes les régions. Un contenu qui en dépend change avec la région, comme toute expression qui dépend de SR. Une table en lecture seule a un exemplaire par fréquence vue : deux `upsampling` de même facteur partagent la leur, que personne n'écrit. Une table en lecture-écriture a un exemplaire par occurrence : son état appartient au lieu où elle est écrite.

## Ce qu'un générateur peut capturer

La règle de la région préserve l'invariant de la propagation (voir « Ce que la propagation garantit »). La règle de la table peut le rompre. Elle repart de l'horloge racine : un signal du contexte qui était sur **S**, ou sur le repère d'une autre table, n'est pas sur un ancêtre de T.

**[D] Un générateur ne capture que des signaux de l'horloge racine** : des constantes, des sliders, qui y valent leur valeur par défaut, et des tables. C'est la seule erreur d'horloge que l'utilisateur puisse commettre :

```faust
process(x) = rdtable(16, x, index);    // erreur : x est capturé
```

Les règles d'horloge, que la propagation applique, la détectent sans vérification à part : le signal capturé est sur une horloge incompatible avec T. Le message dit que le générateur d'une table lit un signal qui n'est pas sur l'horloge racine.

## L'initialisation comme un tout

L'initialisation est un seul objet : l'ensemble des tables du programme, ordonné par leurs dépendances, sous leur parent commun, l'horloge racine. **[D]**

- **Les tables sont recensées sur tout le programme**, qu'elles apparaissent dans `process` ou dans le générateur d'une autre table. Elles sont toutes au même niveau : aucune n'est à l'intérieur d'une autre.
- **Elles sont ordonnées une fois**, selon leurs dépendances. Chaque table reçoit une étape de l'horloge racine, postérieure à celles des tables qu'elle lit : elle la reçoit quand la propagation de son générateur s'achève. Une table ne lit donc que le passé, et l'exécution vient après toutes.
- **Elles sont accessibles les unes aux autres par leur parent commun.** Une table remplie est un signal de l'horloge racine : elle est visible de tous les repères, y compris de celui d'une table postérieure et de toute région de l'exécution.

Deux conditions accompagnent la sérialisation :

- le sens du programme ne dépend pas de l'ordre choisi entre deux tables indépendantes, puisqu'elles ne se lisent pas ;
- l'ordre est fixé par une règle, celle qui vient d'être dite, pour que le compilateur reste déterministe.

Le compilateur n'a longtemps pas procédé ainsi : il compilait une table dans le conteneur du générateur qui la lit. Une table dont le générateur lit une autre table n'était de ce fait pas compilée correctement, et cela depuis toujours : le défaut n'était pas propre à la branche de certification. Il a été constaté le 14 novembre sur `master-dev-certification-4` : en `cpp` la table lue n'était jamais remplie, en `ocpp` l'édition de liens du code émis échouait. Il y est corrigé depuis le commit `e6c3f64c9`, pour les sorties `cpp`, `c` et `ocpp` : une table constante appartient au programme, et elle est remplie une seule fois, après les tables que lit son générateur. C'est ce que cette section demande, réalisé sans horloges. Un même générateur pour deux tables de tailles différentes était déjà correct : une classe par générateur, une instance par table.

## Un slider dans un générateur

Un slider est visible depuis le repère d'une table, et il y vaut sa valeur par défaut : le générateur le voit comme une constante. La table est donc calculable à l'initialisation, et un réglage fait ensuite ne la modifie pas. Le compilateur actuel refuse un générateur qui lit un slider (`checkInit failed`) : c'est une extension. **[D]**

# L'entrelacement

`interleaved(n, m, C)` sert au traitement par trames, et en particulier au traitement spectral. Ce chapitre a ses propres lettres : n et m sont des nombres d'entrées et de sorties, k la taille d'une trame. La lettre k étant prise, l'horloge courante y est notée p ; t est un instant de p, q un instant de l'horloge de C.

## La primitive

**[D]** `interleaved(n, m, C)` transforme un circuit C à k·n entrées et k·m sorties en un circuit à n entrées et m sorties, dont chaque signal porte k signaux entrelacés. La taille k se déduit des arités de C : les deux quotients doivent être entiers et égaux, sinon la construction est refusée. C s'exécute une fois tous les k instants, quand une trame est complète.

**[D] Le mot-clé est `interleaved`** (décision du 8 décembre ; c'était `framed` auparavant) : `interleaved(n, m, C)` est une version de C qui travaille sur des signaux entrelacés. Chacune de ses n entrées porte k signaux entrelacés dans le temps, l'échantillon t appartenant au signal t mod k, et de même chacune de ses m sorties ; C les voit séparés. Le mot `interleave`, d'abord envisagé, n'est pas disponible : `routes.lib` définit déjà `ro.interleave(R, C)`, une permutation de fils sans horloge, que les librairies standard utilisent. `interleaved` n'est défini nulle part dans les bibliothèques, ni dans les exemples. L'entrelacement est ici temporel, au sein d'un même signal, et non celui des canaux d'un tampon multicanal.

Avec n = m = 1 et k = 4, (a0, b0, c0, d0) étant les sorties de C pour la première trame :

| instant | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| entrée | x0 | x1 | x2 | x3 | x4 | x5 | x6 | x7 |
| C reçoit | | | | x0 x1 x2 x3 | | | | x4 x5 x6 x7 |
| sortie | 0 | 0 | 0 | a0 | b0 | c0 | d0 | a1 |

La latence est de k − 1 instants : une trame n'est traitée qu'une fois complète.

## Détresser et tresser

Deux opérations font le travail à la frontière de la région. Elles portent l'horloge c de C. C'est c = p · r, où r est la **cadence de trame** de taille k : elle vaut 1 au dernier instant de chaque trame, quand t mod k = k − 1, et 0 aux autres instants.

`Unbraid(c, x, j, k)`
:   L'entrée qui détresse. x est un signal du parent. `Unbraid(c, x, j, k)` est le signal de c qui vaut, à chaque instant de c, l'échantillon numéro j de la trame qui vient de se terminer, pour 0 ≤ j < k.

`Braid(c, y₀, …, yₖ₋₁)`
:   La sortie qui tresse. Les yⱼ sont des signaux de c. `Braid(c, y₀, …, yₖ₋₁)` est le signal du parent qui les déroule un par un, pendant les k instants qui suivent leur calcul.

```math
⟦\mathsf{Unbraid}(c, x, j, k)⟧_c(q) = ⟦x⟧_p(k·q + j) \qquad\text{pour } q ≥ 0
```

```math
⟦\mathsf{Braid}(c, y_0, …, y_{k-1})⟧_p(t) = ⟦y_j⟧_c(\mathit{fait}(t) - 1) \qquad\text{avec}\qquad j = (t + 1) \bmod k
```

Tant que la première trame n'est pas complète, fait(t) = 0 : la sortie lit à l'instant −1 et vaut 0, comme `Up`.

**[D]** `Braid` est une sortie, comme `Up` et `Gen` : son résultat est sur le parent de l'horloge qu'elle porte. `Unbraid` est la seule entrée explicite du calcul : son résultat est sur l'horloge qu'elle porte, et son argument doit être visible depuis le parent. Les deux portent une horloge, puisqu'elle ne se déduit pas de leurs arguments.

**[D]** Les deux portent aussi la taille k de la trame, dont leurs équations ont besoin : `Unbraid` par son dernier argument, `Braid` par le nombre de ses arguments. Elle figure donc deux fois, dans la cadence de trame et dans l'opération, comme la taille L d'une table figure dans sa cadence et dans `ROTbl` ou `WRTbl`.

## La règle de l'entrelacement

```
⟦interleaved(n, m, C)⟧ₚ(x₀ … xₙ₋₁) = (o₀ … oₘ₋₁)

  c        = p · r,   r la cadence de trame de taille k
  (y_b,j)  = ⟦C⟧_c( … Unbraid(c, x_e, j, k) … )    e < n,  j < k
  o_b      = Braid(c, y_b,0, …, y_b,k−1)           b < m
```

- **L'horloge de C** est une sélection périodique de p.
- **La fréquence d'échantillonnage vue par C** est celle de l'extérieur. **[D]** C traite des trames : ses k entrées sont k échantillons successifs du signal, pris à cette fréquence, et c'est elle qui donne leur sens aux grandeurs d'un traitement spectral, comme la largeur SR / k d'une bande. La cadence de trame est une sélection, mais `interleaved` n'est pas un `downsampling` : celui-ci ne garde qu'un échantillon sur k, alors qu'ici aucun n'est perdu.
- **L'entrée** numéro e·k + j de C est `Unbraid(c, x_e, j, k)` : les k échantillons de la trame de la première entrée, puis ceux de la deuxième, etc.
- **La sortie** numéro b tresse les k sorties de C de numéros b·k à b·k + k − 1.
- **Avec k = 1**, la cadence de trame est la cadence 1 : il n'y a pas de région, et `interleaved(n, m, C)` est C.

## L'équivalence avec les autres opérations

Les deux opérations n'ajoutent aucun concept : elles s'expriment avec celles que l'on a déjà.

Unbraid
:   `Unbraid(c, x, j, k)` est le retard `Delay(p, x, k−1−j)`, pris dans le parent et vu depuis c. À l'instant q de c, la vue lit le parent à l'instant k·q + k − 1, où ce retard vaut x(k·q + j) : les k retards font la trame.

Braid
:   `Braid(c, y₀, …, yₖ₋₁)` vaut, à l'instant t du parent, la sortie `Up(c, yⱼ)` pour j = (t + 1) mod k. À l'instant t = k·q + k − 1 + j, c'est yⱼ(q).

Cette écriture est une définition, et un moyen de vérification : un interpréteur doit trouver les mêmes valeurs par les deux chemins. Ce n'est pas une façon de compiler. Elle demande k·n retards, k·m sorties et, à chaque instant, un choix parmi k : un coût proportionnel à k par échantillon.

**[D] C'est la raison d'en faire une primitive.** `Unbraid` et `Braid` se compilent par deux tampons de trame, l'un rempli et l'autre lu d'un échantillon par instant, pour un coût constant.

## Ce que la primitive ne règle pas

- **Le corps reste un circuit scalaire.** C a k·n entrées : pour une FFT de taille k, le code émis grandit avec k. La taille jusqu'à laquelle cela reste praticable est à mesurer.
- **Les trames ne se recouvrent pas.** Un traitement spectral à trames fenêtrées qui se chevauchent s'écrit autour de la primitive : deux `interleaved` en parallèle, l'un sur le signal retardé d'une demi-trame, puis une somme.

# Les règles d'horloge

Une règle d'horloge dit sur quelle horloge est le résultat d'une opération, et à quelles conditions ses arguments y sont visibles.

## Trois sortes d'opérations

Sans mémoire
:   L'arithmétique, `select2`, `RDTbl`, `ROTbl`. L'horloge du résultat est la plus profonde de celles des arguments.

À horloge
:   `Mem`, `Delay`, `Prefix`, `Fir`, `Iir`, `Irm`, `Waveform`, `WRTbl`, une fonction étrangère sans argument, et l'entrée `Unbraid` d'un entrelacement. L'horloge du résultat est l'horloge p · r que porte l'opération.

Sortie
:   `Up`, `Gen` pour une table, et `Braid` pour un entrelacement. L'horloge du résultat est le parent p de l'horloge p · r que porte l'opération.

Une opération est **à horloge** quand son résultat dépend du nombre d'instants écoulés. Un retard de 1 sur une horloge n'est pas un retard de 1 sur une autre :

```faust
ramp = +(1) ~ _;
process = ramp, ondemand(ramp);   // deux rampes distinctes
```

**[D] Une opération porte une horloge quand cette horloge ne se déduit pas de ses arguments.** Deux sortes d'opérations en portent une : les opérations à horloge et les sorties.

| Opération | Pourquoi l'horloge ne se déduit pas |
| :--- | :--- |
| `Delay(k, x, d)` | x peut venir d'un ancêtre de k : une constante retardée dans un `ondemand` |
| `WRTbl(k, L, gen, w, x)` | de même : w et x peuvent être des sliders |
| `Up(p · r, y)` | la cadence r n'est nulle part ailleurs |
| `Gen(T, g)` | g peut être une constante, sur l'horloge racine |
| `Unbraid(c, x, j, k)` | x est un signal du parent, non de c |
| `Braid(c, y₀, …, yₖ₋₁)` | les yⱼ peuvent venir d'un ancêtre de c |

`ROTbl(L, gen)` n'en porte pas : son horloge est celle de ses arguments, l'horloge racine. La condition « aucune opération à horloge sur l'horloge racine » reste ainsi sans exception.

**[D] La cadence est visible.** Une opération à horloge s'écrit avec son horloge sous la forme parent · cadence : `Delay(p · r, x, d)`, `Mem(p · r, x)`, comme la sortie `Up(p · r, y)`. Trois remarques :

- au niveau principal, un retard s'écrit `Delay(⊤ · count, x, d)`, la cadence étant la longueur des blocs ;
- la cadence 1 étant neutre, `Delay(p · 1, x, d)` est `Delay(p, x, d)` : une opération à horloge écrite dans une région de cadence 1 est celle de l'horloge courante. Pour la sortie, c'est différent : une telle région n'en a pas ;
- l'écriture parent · cadence n'exclut pas l'horloge racine, puisque ⊤ = ⊤ · 1. La règle « aucune opération à horloge sur l'horloge racine » est donc une condition des règles d'horloge. Elle se lit sur les arbres : la cadence de **S** est le nœud `Count`, qui n'est jamais la constante 1, même quand les blocs n'ont qu'un échantillon.

La cadence ne joue pas le même rôle dans les deux cas. Dans une sortie, elle entre dans le calcul de la valeur. Dans une opération à horloge, elle dit **quand** l'opération s'exécute : dans son propre repère, l'opération ne compte que les instants écoulés. La cadence n'entre dans sa valeur que par la vue de ses arguments, quand ils viennent d'un ancêtre.

## Les règles d'inférence

Deux jugements : ⊢ s : c se lit « s est un signal d'horloge c », et ⊢ c ok se lit « c est une horloge bien formée ».

```inference (racine)
---
⊢ ⊤ \ ok
```

```inference (clk)
⊢ p \ ok; ⊢ r : a; p ≤ a; r ∈ ℕ
---
⊢ p · r \ ok
```

```inference (constante)
---
⊢ v : ⊤
```

```inference (slider)
---
⊢ u : ⊤
```

```inference (base)
---
⊢ count : ⊤ \qquad ⊢ τ(L, G) : ⊤
```

```inference (entrée)
---
⊢ x : \mathbf{S}
```

```inference (op)
⊢ s1 : c1; ⊢ s2 : c2; …; compat(c1, c2, …); c = c1 ⊓ c2 ⊓ …
---
⊢ ⋆(s1, s2, …) : c
```

```inference (mem)
⊢ c \ ok; ⊢ s1 : c1; ⊢ s2 : c2; c ≤ c1; c ≤ c2; c ≠ ⊤
---
⊢ Delay(c, s1, s2) : c
```

```inference (up)
⊢ c \ ok; ⊢ y : a; c ≤ a; c ≠ ⊤
---
⊢ Up(c, y) : parent(c)
```

```inference (hyp)
---
Γ, W : c ⊢ Proj(i, W) : c
```

```inference (proj)
Γ, W : c ⊢ e1 : c1; Γ, W : c ⊢ e2 : c2; …; compat(c1, c2, …); c = c1 ⊓ c2 ⊓ …
---
Γ ⊢ Proj(i, W) : c
```

- v est une constante, u un slider, x une entrée de `process` ; count et τ(L, G) sont les cadences des repères de base.
- (op) : les horloges des arguments doivent être compatibles deux à deux, ce que note compat(c₁, c₂, …) : elles forment alors une chaîne. L'horloge du résultat est la plus profonde, notée c₁ ⊓ c₂ ⊓ …. Si deux arguments sont sur des horloges incompatibles, la règle échoue. Elle est analogue à la règle de temporalité de `ATTRIBUTES.md`, qui prend le join des arguments consultés : l'ordre y est écrit dans l'autre sens, la variabilité croissant avec la profondeur. Mais ce join existe toujours, alors que la règle (op) échoue quand il n'y a pas de plus profonde.
- (mem) est écrite pour `Delay` ; elle vaut pour toute opération à horloge, `WRTbl` comprise. (up) vaut aussi pour `Gen`, dont le résultat est sur l'horloge racine, parent de l'horloge de la table, et pour `Braid`. `Unbraid(c, x, j, k)` suit (mem), avec une condition plus forte : x doit être visible depuis le parent de c.
- (mem) et (up) sont écrites avec l'horloge c elle-même, et non avec p · r : le parent d'une sortie est parent(c), ce qui n'a qu'un sens puisque c n'est pas l'horloge racine et que sa cadence n'est donc pas la cadence 1.
- (proj) et (hyp) : e₁, e₂, … sont les définitions du groupe W. Elles se réfèrent au groupe ; on les vérifie donc sous l'hypothèse W : c, que (hyp) permet d'utiliser, puis on contrôle que c est bien la plus profonde de leurs horloges. Ce n'est pas une itération : dès que la boucle de retour est effectivement lue, c est l'horloge que porte le `Mem` qui la ferme. Γ rassemble les hypothèses sur les groupes qui englobent W ; les autres règles le transmettent sans le lire, et il n'y est pas écrit.
- (proj) : les projections d'un groupe partagent une horloge, comme elles partagent une variabilité (« le groupe est couplé »). **[D]**
- (clk) : r entier, positif ou nul, est une obligation de certification, prise sur la forme normale. Pour une région du langage, elle demande en plus que la cadence soit une sélection ou une subdivision, ce qui se lit dans un intervalle : N constant et ≥ 1 pour `upsampling` et `downsampling` ; pour `ondemand`, la demande h dans [0, 1], avant sa conversion en entier. **[D]** Une demande flottante est donc permise : le compilateur vérifie son intervalle et ajoute la conversion. Une demande de 0.5 vaut 0, et la région ne s'exécute pas.
- **[D] Si cette preuve échoue, la certification échoue.** Il n'y a pas de repli pour une cadence, à la différence d'un index de table ou du sélecteur de `switch` (voir l'exemple « Aiguillage »), qui sont saturés : une cadence corrigée en silence changerait le nombre d'exécutions d'une région.
- Toutes les règles demandent des arguments visibles depuis l'horloge où ils sont lus. À la propagation, elles ne peuvent échouer que d'une façon : un générateur de table qui capture un signal hors de l'horloge racine. C'est une erreur de l'utilisateur.
- Dans un programme dont la propagation a réussi, leurs conditions de visibilité ne peuvent plus échouer : sous l'horloge courante k, tout signal lu au niveau de k a pour horloge un ancêtre de k, et ces ancêtres forment une chaîne. C'est un invariant que chaque transformation doit préserver. Sa vérification est une obligation de certification ; une violation est alors un défaut du compilateur. **[D]**

## Règles de valeur

Pour les attributs de valeur (nature, booléanité, intervalle), `Up(p · r, y)` a les attributs de valeur de y. De la cadence r, seule compte la possibilité qu'elle soit nulle au premier instant :

- si la cadence vaut au moins 1 au premier instant du parent : la valeur de y. C'est toujours le cas d'une subdivision ;
- sinon : la valeur de y **unie à** 0, ce que vaut la sortie tant que p · r n'a pas commencé.

La sortie porte l'union avec la valeur initiale, exactement comme le retard dans `FIXPOINT-SPEC.md` (Y@#1 = Y ⊔ α(0)).

Conséquence à garder en tête : une valeur sortie d'un `ondemand` a 0 dans son intervalle, ce qui pèse sur la certification d'un retard ou d'un index qui en dépend. Ce 0 est accepté : la sortie n'a pas de valeur initiale explicite, qui serait à `Up` ce que `Prefix` est à `Mem`. `prefix` lui-même n'est presque jamais utilisé. **[D]**

Pour les attributs de temporalité, la sortie consulte y et r : leurs deux temporalités entrent dans celle du résultat.

Pour un entrelacement, `Unbraid(c, x, j, k)` a les attributs de valeur de x, et `Braid(c, y₀, …, yₖ₋₁)` l'union de ceux des yⱼ, unie à 0.

L'horloge d'une opération à horloge n'entre dans aucun de ces attributs de valeur. Le domaine d'horizon, ci-dessous, est plus fin : la cadence y entre par son intervalle, et l'horloge par son horizon.

## Le domaine d'horizon

Dans le domaine d'horizon (`HORIZON.md`), l'intervalle d'un signal est une forme affine du temps : x(t) ∈ [a₀ + a₁·t, b₀ + b₁·t] pour 0 ≤ t ≤ H, où H est l'horizon. Avec les horloges, ce temps n'est plus unique.

**[D] Chaque forme est écrite dans le temps de l'horloge de son signal.** À l'intérieur d'un repère rien ne change : `Mem`, `Delay` et les compteurs se résolvent comme aujourd'hui. Seules les deux opérations qui traversent une frontière convertissent une forme, la vue et la sortie. C'est la même répartition que dans la sémantique.

**[P]** Les règles qui suivent sont déduites des définitions de la remontée et de la sortie. Elles sont proposées : elles n'ont pas été confrontées au code de `HorizonAlgebra`, et sont à valider lors de l'implémentation.

**La valeur d'une horloge.** Dans ce domaine, une horloge p · r est son parent et l'intervalle [rmin, rmax] de sa cadence : rmin est sa plus petite valeur aux instants où le parent tourne, rmax la plus grande. Une cadence qui dépend du temps est d'abord effondrée vers son intervalle-horizon : sa somme serait quadratique. De cet intervalle viennent deux encadrements, où t est un instant de p et n un instant de p · r :

| Grandeur | Minorant | Majorant |
| :--- | :--- | :--- |
| fait(t) − 1, l'instant courant | rmin·(t+1) − 1 | rmax·(t+1) − 1 |
| π(n), la remontée | (n − rmax + 1) / rmax | n / rmin ; l'horizon de p si rmin = 0 |

Si rmax = 0, l'horloge n'a aucun instant : il n'y a ni vue ni forme, et toute sortie vaut 0. On suppose donc rmax ≥ 1. Le minorant de π(n) est négatif pour n < rmax − 1 ; on le remplace alors par 0.

**L'horizon d'une horloge.** L'horizon déclaré compte des échantillons : c'est celui du repère **S**. Pour une région, si l'horizon de p est Hₚ, celui de p · r est rmax·(Hₚ + 1) − 1. Il vaut donc Hₚ dans un `ondemand`, et environ N·Hₚ dans un `upsampling` de cadence N. Les repères de base ne suivent pas cette formule : l'horizon de **S** est déclaré, et le repère d'une table de taille L a exactement L instants, ce qui borne par L un compteur écrit dans un générateur.

**Les deux conversions.** La vue remplace t par l'encadrement de π(n) ; la sortie remplace n par celui de fait(t) − 1. Les deux tableaux valent pour des formes croissantes (a₁ ≥ 0, b₁ ≥ 0).

La vue, depuis p · r, d'un signal de p :

| Borne | Cas général | Si rmin = 0 |
| :--- | :--- | :--- |
| basse | a₀ + a₁·(n − rmax + 1)/rmax | la même |
| haute | b₀ + b₁·n/rmin | b₀ + b₁·Hₚ |

La sortie `Up(p · r, y)` :

| Borne | Cas général | Si rmin = 0 |
| :--- | :--- | :--- |
| basse | a₀ + a₁·(rmin·(t+1) − 1) | min(a₀, 0) |
| haute | b₀ + b₁·(rmax·(t+1) − 1) | la même, unie à 0 |

La vue divise donc les pentes par la cadence, la sortie les multiplie. Quand la cadence peut être nulle, la borne haute d'une vue s'effondre vers sa valeur à l'horizon du parent, et la sortie est unie à 0. Les tableaux se lisent borne par borne : pour une borne de pente négative, les rôles de rmin et rmax s'échangent, et la sortie reste unie à 0 quand rmin = 0.

Les règles de valeur unissent la sortie à 0 quand la cadence peut être nulle au premier instant. Le domaine d'horizon ne connaît de la cadence que son intervalle : il le fait dès que rmin = 0, même si la cadence vaut 1 au premier instant, comme celle d'un `downsampling`. C'est plus large, et sûr.

Deux vérifications, avec un compteur y(n) = n + 1 écrit dans la région :

- dans un `ondemand` (rmin = 0, rmax = 1), la sortie est dans [0, 1 + t] : il n'y a pas plus de t + 1 demandes ;
- dans un `upsampling` de cadence 4, la sortie vaut 4 + 4·t : la pente est multipliée par 4.

**Les dates.** Un diagnostic daté à l'instant n de p · r l'est, dans le temps de p, à π(n) : au plus tôt à (n − rmax + 1) / rmax. On remonte ainsi jusqu'aux échantillons.

## Une différence avec les langages synchrones

Dans Lustre et Lucid Synchrone, tous les opérandes d'une opération ont la même horloge, et l'échantillonnage s'écrit (`when`). Ici un signal d'un repère ancêtre est visible sans opération, et seule la sortie s'écrit.

# Lois

On note c = p · r.

Subdivision
:   si c est une subdivision et si y est un signal d'une horloge ancêtre de p, `Up(c, y)` = y. Entrer puis sortir ne change rien.

Sélection
:   si r ≤ 1, `Up(c, y)` vu de c vaut y. Sortir puis rentrer ne change rien. En particulier `Mem(c, Up(c, y))` = `Mem(c, y)`.

Distribution
:   `Up(c, ⋆(y₁, y₂))` = ⋆(`Up(c, y₁)`, `Up(c, y₂)`), à condition que r(0) ≥ 1 ou que ⋆(0, 0) = 0. Sans cette condition les deux membres diffèrent avant le premier instant de c.

Retards
:   `Delay(c, Delay(c, x, d₁), d₂)` = `Delay(c, x, d₁ + d₂)`, à horloge égale et pour un retard intérieur d₁ constant. Si d₁ varie, le membre gauche le lit à l'instant n − d₂, le membre droit à l'instant n.

Retard vu d'une sélection
:   si r ≤ 1 et si x est un signal visible depuis c, `Mem(p, Up(c, x))` vu de c vaut `Mem(c, x)`.

Composition
:   pour deux cadences booléennes, (p · h₁) · h₀ a les mêmes instants que p · (h₁ × `Up(p · h₁, h₀)`). C'est h₀ ⊗ h₁ de la spec v5. Si h₀ est visible depuis p, cette cadence vaut h₁ × h₀ : aux instants où h₁ vaut 1, la sortie de h₀ est h₀ elle-même, par la loi de sélection, et ailleurs le produit est nul. Si aucune des deux cadences n'est la constante 1, les deux horloges ne sont pas égales, puisque leurs parents diffèrent ; mais si aucun signal ne vit sur l'horloge intermédiaire p · h₁, la cadence h₀ comprise, deux sorties successives se réduisent à une seule.

Cadence nulle
:   si r est la cadence 0, c n'a aucun instant où elle tourne, et toute sortie `Up(c, y)` vaut 0. c reste une horloge ordinaire, qui garde son parent.

La fusion `ondemand(P)(h) : ondemand(Q)(h)` = `ondemand(P:Q)(h)` découle de la loi de sélection et de l'égalité des horloges. Elle est fausse pour un `upsampling`.

# Exemples

On note c = **S** · h. Les codes sont ceux que les règles désignent ; ils n'ont pas été produits par un compilateur.

## Sample and hold

`ondemand(_)` donne `Up(c, x)`.

```c
if (h) { fUp0 = input1[i]; }
output0[i] = fUp0;
```

## Bruit sous-échantillonné

`ba.beat(100) : ondemand(no.noise)`. Le bruit est un groupe V de définition `Mem(c, Proj(0,V)) * 1103515245 + 12345`, d'horloge c. La sortie est `Up(c, Proj(0,V) * 4.65e-10)`. Le code est celui des slides IFC-24.

## Ondemand imbriqués

`ondemand(ondemand(C))`, avec deux demandes h₁ et h₀ venues de l'extérieur : aucun signal ne vit sur l'horloge intermédiaire. Par la loi de composition, les deux sorties se réduisent à une seule, sur la seule horloge **S** · (h₁ × h₀).

## Récursion à travers la frontière

```faust
process(h) = y letrec { 'y = ondemand(+(1))(h, y); };
```

La définition du groupe est `Up(c, Mem(S, Proj(0,U)) + 1)`. Par la loi du retard vu d'une sélection, l'état passe dans la région :

```c
if (h) { iRec0 = iRec0 + 1; }
```

## Upsampling et filtre

`upsampling(+ ~ *(0.5))` avec c = **S** · N. L'entrée, d'horloge **S**, est vue depuis c : elle garde sa valeur pendant les N instants. La sortie est `Up(c, Proj(0,W))`, la valeur après les N itérations.

```c
for (int j = 0; j < N; j++) {
    fRec0[0] = input1[i] + 0.5f * fRec0[1];
    fRec0[1] = fRec0[0];
}
output0[i] = fRec0[0];
```

## Constante

`ondemand(1)` donne `Up(c, 1)` : 0 jusqu'à la première demande, puis 1. C'est la sémantique de la spec v5.

## Aiguillage

`switch(C₀, …, Cₘ₋₁)` est une primitive à venir. Elle reçoit m circuits de mêmes arités et construit un circuit qui a une entrée de plus, le sélecteur s. À chaque instant, seul le circuit numéro s s'exécute ; chaque circuit garde son état, figé quand il n'est pas choisi.

Le calcul l'exprime sans rien ajouter. L'horloge courante est notée ici p, comme dans le chapitre « L'entrelacement » :

```
⟦switch(C₀ … Cₘ₋₁)⟧ₚ(s, x…) = (o…)

  cᵢ    = p · (s = i)
  (yᵢ)  = ⟦Cᵢ⟧_cᵢ(x…)
  o     = Up(cᵢ, yᵢ)   pour i = s
```

Chaque circuit est dans une sélection, et les cadences sont complémentaires : une seule vaut 1 à chaque instant. Dans le langage, c'est `par(i, m, ondemand(Cᵢ)(s == i))` suivi d'un sélecteur.

Le sélecteur doit désigner l'un des m circuits, sans quoi aucun ne s'exécute. Il est traité comme l'index d'une table : son appartenance à [0, m − 1] est une obligation de certification, lue dans son intervalle, et il est saturé dans cet intervalle quand la preuve échoue. **[D]**

La primitive apporterait deux choses :

- **le code** : un seul `switch` au lieu de m tests suivis d'une sélection ;
- **l'intervalle** : chaque `Up(cᵢ, yᵢ)` a 0 dans son intervalle, donc la sortie de la traduction aussi. Or le circuit choisi vient toujours de s'exécuter. La primitive, qui sait les cadences complémentaires, rendrait l'union des intervalles des yᵢ, sans le 0.

# La place dans l'approche algébrique

## L'horloge dans la signature

L'arbre de signaux est l'algèbre initiale de la signature (`FAUSTALGEBRA.md`). Si l'arbre portait une horloge que la signature ignore, une transformation qui passe par `Delay(x, d)` rebâtirait un retard sans horloge : c'est la lacune de fidélité décrite dans `LES-ALGEBRES-DE-TRANSFORMATION.md`. L'horloge fait partie de la dénotation d'un retard ; sa place est dans la signature.

Dans ce chapitre, `T` est le paramètre de type de la signature `FaustAlgebra<T>`, et non l'horloge d'une table.

**[D] L'horloge est une structure fixe, dont les cadences sont des `T`.** Une horloge n'est pas un signal, et sa structure ne dépend pas de l'interprétation : c'est toujours un parent et une cadence. Ce qui varie avec `T`, c'est seulement la représentation de la cadence, qui est un signal. La signature garde donc son unique paramètre, et l'horloge y est une structure définie une fois :

```cpp
template <typename T> struct Clock {
    Clock<T> parent() const;
    T        cadence() const;
    bool     isRoot() const;      // parent() == *this, cadence() == 1
};
```

Les opérations qui portent une horloge, c'est-à-dire les opérations à horloge et les sorties, reçoivent une horloge de plus :

```cpp
virtual T Delay(const Clock<T>& clk,
                const T& x, const T& d) const = 0;
virtual T Up(const Clock<T>& clk, const T& y) const = 0;
```

L'horloge racine et la dérivation ne sont pas des opérations que chaque algèbre interprète : ce sont les constructeurs de la structure, les mêmes pour toutes. Dans l'arbre de signaux, ils sont des nœuds :

```adt
Clock ::= Root
        | Derive(Clock, Sig, Occ)
```

- `Root` est l'horloge racine : `Root` = `Derive(Root, 1)`. Plus généralement `Derive(p, 1)` = p. Quand une cadence se simplifie en la constante 1 après la propagation, la forme normale doit réécrire d'abord la sortie, `Up(Derive(p, 1), y)` en y, puis la dérivation, `Derive(p, 1)` en p : dans l'autre ordre, il resterait `Up(p, y)`, qui est un autre terme.
- `Derive(Clock, Sig, Occ)` est l'horloge de ce parent et de cette cadence, qui est un signal entier du parent, au lieu que nomme l'occurrence. L'occurrence est un numéro : une feuille de l'horloge, qu'aucune transformation ne réécrit, et que chaque algèbre transporte sans l'interpréter. L'horloge des échantillons et une horloge écrite pour une loi n'en ont pas.
- Deux cadences sont des signaux de l'horloge racine qui ont leur propre nœud : `Count`, noté count dans le texte, est la longueur des blocs, la cadence de **S** ; `TblRate(L, G)`, noté τ(L, G), est la cadence d'une table, identifiée par sa taille et le circuit de son générateur.

Les opérations qui portent une horloge l'ont pour premier argument ; les trois dernières lignes n'en portent pas :

```adt
Sig ::= Up(Clock, y)
      | Gen(Clock, g)
      | WRTbl(Clock, L, gen, w, x)
      | Mem(Clock, x)
      | Delay(Clock, x, d)
      | Prefix(Clock, x0, x)
      | Fir(Clock, x, coefs)
      | Iir(Clock, x, coefs)
      | Irm(Clock, x, coef)
      | Waveform(Clock, w)
      | FFun0(Clock, f)
      | Unbraid(Clock, x, j, k)
      | Braid(Clock, y0, y1, …)
      | ROTbl(L, gen)
      | Count
      | TblRate(L, G)
```

`Up`, `Gen` et `Braid` sont les sorties, `Unbraid` l'entrée d'un entrelacement ; `FFun0` est une fonction étrangère sans argument ; `ROTbl`, la table en lecture seule, n'a pas d'horloge, non plus que les deux cadences `Count` et `TblRate`.

Ce choix a trois raisons.

- Une horloge n'est pas un `T` : `Clock<T>` et `T` sont deux types distincts, et intervertir une horloge et un signal est une erreur de compilation. Aucune algèbre n'a à inventer la nature ou l'intervalle d'une horloge.
- La structure n'est pas un second paramètre libre : `FaustAlgebra<T>` garde sa forme, et seules les opérations qui comptent le temps changent.
- La signature a déjà des structures fixes remplies de `T` : `Fir` et `Sum` prennent un vecteur de `T`.

Chaque algèbre reçoit l'horloge avec ses cadences déjà interprétées dans son domaine :

| Algèbre | Ce qu'elle reçoit | Ce qu'elle en fait |
| :--- | :--- | :--- |
| arbres | les arbres des cadences | elle rebâtit le terme d'horloge |
| intervalles | les intervalles des cadences | les bornes pour convertir le temps d'un repère en temps de son parent |
| nature, booléanité | les natures des cadences | rien |

L'adaptateur évalue chaque cadence de l'horloge avant d'appeler l'opération, comme il le fait déjà pour les bornes d'un slider, rangées dans une liste imbriquée.

Une algèbre abstraite ne peut pas reconnaître que deux horloges sont la même : deux cadences différentes peuvent avoir le même intervalle. L'identité d'une horloge n'existe qu'au niveau des arbres. Le calcul de l'horloge d'un signal, qui en a besoin, lit le nœud lui-même.

## Les deux formes

`LA-FORME-DE-CALCUL.md` distingue la forme normale, où l'on certifie, de la forme de calcul, qui porte les décisions comme données.

Forme normale
:   L'horloge est l'opérande ci-dessus. La certification y prouve, pour chaque horloge dérivée, que la cadence est un entier positif ou nul.

Forme de calcul
:   La cadence est une décision : l'horloge dérivée porte les bornes certifiées de sa cadence, `Derive(parent, rate, rmin, rmax)`, comme `Delay(line, d, dmin, dmax)`. La génération y lit la forme du code, sans relire d'intervalle : rmax ≤ 1 donne un `if`, rmin ≥ 1 une boucle ; une cadence d'intervalle [1, 1] qui n'est pas la constante 1 donne un `if`. L'horloge se porte sur la ligne, `DelayLine(clk, x, n)` ; ses lectures et les prises d'un `Fir` n'en ont pas besoin.

Cône des décisions
:   La cadence d'une horloge atteint une décision mémoire (le nombre d'exécutions d'une région). Elle est dans le cône et n'est jamais réécrite par la forme de calcul.

Typage léger
:   L'horloge dit sur quel repère un signal est défini. Elle ne remplace pas la variabilité : qu'un signal de l'horloge racine soit constant ou change à chaque bloc reste l'affaire de celle-ci.

## Les groupes récursifs

**[D]** Un groupe récursif ne porte pas d'horloge. C'est le `Mem` qui ferme sa boucle qui la porte. Les groupes récursifs restent ainsi une notion générale des arbres, indépendante des signaux Faust et de leurs horloges.

L'horloge des projections d'un groupe se déduit de ses définitions : c'est la plus profonde de leurs horloges. Ce calcul n'est pas un point fixe. Dans une définition, toute référence au groupe passe par une opération à horloge, et l'horloge d'une telle opération ne dépend pas de celle de ses arguments : l'horloge du groupe ne peut donc pas influencer celle de sa propre définition. Quelle que soit l'horloge que l'on suppose au groupe pour évaluer ses définitions, le résultat est le même, et une seule évaluation suffit. Le contrôle de visibilité, lui, se fait avec l'horloge ainsi trouvée : c'est la lecture sous hypothèse de la règle (proj).

Le résultat est l'horloge courante sous laquelle la propagation a créé le groupe, dès que la boucle de retour est effectivement lue. Si le moteur de calcul d'attributs demande une valeur de départ pour les groupes récursifs, l'horloge racine convient pour le calcul, sans dispenser de ce contrôle ; la valeur de départ de la variabilité, transposée en « horloge des échantillons », ne convient pas pour un groupe écrit dans le générateur d'une table.

**[D] Pas de regroupement à travers une région.** La forme normale regroupe les définitions récursives selon les composantes fortement connexes de leurs projections : deux groupes qui se lisent l'un l'autre n'en font plus qu'un. Hors des régions, c'est légitime : deux récursions emboîtées sur la même horloge n'en forment qu'une. Mais une récursion à l'intérieur d'une région et une récursion à l'extérieur qui se lisent l'une l'autre, à travers un `upsampling`, un `ondemand`, un `downsampling` ou un `interleaved`, ne sont pas sur la même horloge, et ne doivent pas être réunies : un seul groupe donnerait à la projection extérieure l'horloge de la région. Elles restent deux groupes, chacun lisant l'autre. Une sortie de région (`Up`, `Braid`) est donc une frontière du regroupement : une référence qui la traverse ne réunit pas deux composantes. Le critère ne demande pas de calculer les horloges : un cycle qui mêle deux horloges passe par une sortie, car on ne sort d'une région que par sa sortie. Une définition seule qui ne se lit qu'à travers une frontière reste une récursion, et garde son groupe.

# Où le code est exécuté

L'horloge d'un signal dit sur quel repère il est défini. Le compilateur choisit en plus où il émet le calcul.

- Une opération à horloge s'exécute sur son horloge, sans choix : un écho inaudible vieillit quand même. La règle `isConditionBoundary` de la branche `master-dev-ocpp-od-fir-2-FIR20` en devient une conséquence.
- Une opération sans mémoire peut s'exécuter sur son horloge, ou sur toute horloge descendante où elle est lue. Descendre vers une sélection, c'est l'appel par nécessité ; rester sur l'ancêtre d'une subdivision, c'est la sortie des invariants de boucle.
- Les étapes des tables sont émises dans le code d'initialisation, dans leur ordre.

Une région d'horloge est un nœud du graphe de son parent : la section suivante dit lequel.

## Les zones de calcul

Les règles d'horloge disent sur quelle horloge un signal est calculé. Il reste à ranger les calculs dans des **zones**. Une zone est un ensemble de calculs d'une même horloge c que le code exécute d'un seul tenant, à chaque instant de c : le corps d'un `if` pour une sélection, celui d'un `for` pour une subdivision. Le compilateur range déjà les calculs dans trois zones, l'initialisation, le bloc et la boucle d'échantillons ; les horloges dérivées en ajoutent, emboîtées dans cette boucle.

L'ordonnancement a quatre étapes.

1. **Placer.** Chaque signal va dans la zone de son horloge. Les zones s'emboîtent comme les horloges : la zone de c = p ·ₒ h est dans la zone de p.
2. **Relier.** Dans une zone, les dépendances sont les dépendances immédiates entre ses signaux, comme aujourd'hui ; une lecture retardée n'en est pas une. Vue de la zone qui la contient, une zone fille compte pour un seul nœud : elle dépend de sa cadence et des signaux du parent qu'elle lit, et une sortie `Up(c, y)` lue par le parent dépend d'elle.
3. **Ordonner.** Chaque zone est triée seule, par un tri topologique de son graphe.
4. **Émettre.** Le code d'une zone suit l'ordre trouvé. Au nœud d'une zone fille, on émet son bloc, `if (h) { … }`, avec son contenu.

Avec `process = ondemand(+(1)~_)(h) * x` et c = **S** · h :

| signal | horloge |
| :--- | :--- |
| h, x | **S** |
| R = 1 + `Delay(c, R, 1)` | c |
| u = `Up(c, R)` | **S** |
| u * x | **S** |

La zone de **S** contient h, x, u, le produit, et un nœud pour la zone de c, qui contient R. L'ordre dans **S** est h, la zone de c, u, le produit.

```cpp
for (int i = 0; i < count; i++) {
    h = …;
    if (h) { R = 1 + R1; u = R; R1 = R; }     // la zone de c
    output0[i] = u * x;
}
```

**Une zone par horloge.** L'horloge d'une région est celle de son occurrence. Un chemin de dépendances immédiates ne peut donc pas sortir d'une horloge et y revenir dans le même instant : il faudrait que les entrées de la région, ou les signaux que son corps capture, dépendent de sa propre sortie sans retard. Le terme serait circulaire, et Faust met un retard dans toute boucle. Chaque horloge a donc une seule zone, et la zone d'un signal est son horloge, emboîtée dans les zones des ancêtres de son horloge.

Deux régions de même cadence ont deux horloges, donc deux zones. Dans

```faust
process = ondemand(A)(h) : (+ ~ *(0.5)) : ondemand(B)(h);
```

A et B ont les mêmes instants, mais deux horloges c₁ = **S** ·₁ h et c₂ = **S** ·₂ h. Le filtre, une opération à horloge de **S**, s'exécute à chaque échantillon, entre les deux :

```cpp
for (int i = 0; i < count; i++) {
    h = …;
    if (h) { a = …; u = a; }           // la zone de c1
    f = u + 0.5 * f1;                   // le filtre, dans la zone de S
    if (h) { b = … f …; v = b; }       // la zone de c2
    output0[i] = v;
    f1 = f;
}
```

Une même expression écrite dans les deux régions donne deux signaux, chacun avec son état, dans sa zone : deux instances d'un même composant. Leurs valeurs sont celles qu'un seul signal aurait, les deux horloges ayant les mêmes instants.

**Le rang.** Le **rang** d'un signal dans une horloge c est le plus grand nombre de sorties de c traversées par un chemin de dépendances immédiates qui mène à lui. Il se trouve par des règles, une pour chaque sorte de signal, et il est défini pour tout signal du programme. Avec les horloges d'occurrence, il vaut 0 pour tout signal de c et de ses descendantes ; un signal du parent lu après une sortie de c y a le rang 1, sans être dans c. Le rang n'est donc plus une donnée de l'ordonnancement : c'est une vérification, et un rang non nul dans sa propre horloge est un défaut du compilateur.

```inference (rg-feuille)
---
rg(v) = 0 \qquad rg(x) = 0
```

```inference (rg-op)
rg(s1) = k1; rg(s2) = k2; …
---
rg(⋆(s1, s2, …)) = max(k1, k2, …)
```

```inference (rg-sortie)
rg(y) = k
---
rg(Up(c, y)) = k + 1
```

```inference (rg-autre-sortie)
rg(y) = k; rg(d) = j; d ≠ c
---
rg(Up(d, y)) = max(k, j)
```

```inference (rg-mem)
rg(d) = j; rg(s1) = k1; rg(s2) = k2; …
---
rg(op(d, …)) = max(j, k1, k2, …)
```

```inference (rg-proj)
rg(e) = k
---
rg(Proj(i, W)) = k
```

```inference (rg-horloge)
rg(p) = k; rg(r) = j
---
rg(⊤) = 0 \qquad rg(p · r) = max(k, j)
```

- (rg-feuille) : une constante, un slider, une entrée.
- (rg-sortie) est la seule règle qui ajoute un détour : elle traverse une sortie de c.
- (rg-autre-sortie) : d est une autre horloge que c. Sa sortie ne compte pas dans le rang dans c.
- (rg-mem) : d est l'horloge que porte l'opération ; s₁, s₂, … sont les arguments lus à l'instant courant. Une lecture retardée ne transmet pas de rang.
- (rg-proj) : e est la définition i du groupe W.
- (rg-horloge) : le rang d'une horloge est celui de ses cadences.

**Ce que l'occurrence a fait disparaître.** Avec des horloges identifiées par leur seul parent et leur cadence, deux régions de même cadence avaient une seule horloge, et une même expression écrite dans les deux était un seul signal, nécessaire en deux lieux. Il fallait alors séparer les lieux : un rang non nul, plusieurs zones pour une horloge, deux boucles successives pour un `upsampling`, un signal reporté de l'une à l'autre, et deux cas refusés, le passé d'un tel signal lu par l'autre boucle et deux boucles dans des zones différentes d'une région englobante. Tout cela venait de ce que l'horloge ne disait pas le lieu.

**Sélection et subdivision.** Lue depuis sa propre horloge, la sortie d'une sélection redonne son signal : à l'instant n de c, `Up(c, y)` vaut y(fait(π(n)) − 1) = y(n) ; celle d'une subdivision donne la valeur du dernier sous-instant. Avec les horloges d'occurrence, aucune sortie n'est lue depuis sa propre horloge ni depuis une descendante : il faudrait, là aussi, que les entrées d'une région dépendent de sa sortie dans le même instant.

**L'état d'une zone.** Chaque horloge a son compteur d'instants, et ses lignes à retard avancent à la fin de son instant. Une ligne appartient à l'horloge de l'opération qui lit le passé, non à celle du signal retardé : c'est le `DelayLine(clk, x, n)` de la forme de calcul. Une sortie coûte une variable, qui garde la dernière valeur calculée.

**La zone dans le graphe.** Le graphe des dépendances est un graphe de signaux, et une zone est un ensemble de signaux. Elle y entre comme un groupe récursif y entre déjà : par un nœud qui représente l'ensemble, et par des projections qui en désignent les membres. `Up(c, y)` est cette projection, « la sortie y de la zone ». La forme normale n'a pas besoin du nœud de la zone ; c'est la forme de calcul qui le fait apparaître, les zones étant une décision d'exécution :

```adt
Sig ::= Zone(Clock, y1, …, yn)
      | Out(Zone, i)
```

`Zone(c, y₁, …, yₙ)` est une zone d'horloge c qui calcule y₁, …, yₙ, et `Out(Z, i)` remplace `Up(c, yᵢ)` : c'est la variable qui garde la dernière valeur de yᵢ calculée par Z.

**Une latitude.** Placer un signal dans une zone de son horloge est le choix le plus simple. Une opération sans mémoire peut aussi descendre dans la zone de ses lecteurs, quand ils sont tous dans une même zone fille : c'est l'appel par nécessité des puces du début de ce chapitre, et une optimisation à faire ensuite.

## Le mode vectoriel des régions

Dans le code scalaire, une région est emboîtée dans la boucle de son parent : un `if (h)` pour un `ondemand`, un `for (j < N)` pour un `upsampling`. Le mode vectoriel découpe le calcul en plusieurs boucles, qui parcourent chacune le bloc entier et communiquent par des tampons ; chacune est simple, régulière, et le compilateur C++ peut la vectoriser. Cette section dit comment les régions s'y placent. Elle compose trois objets.

Les zones
:   Données par les horloges (« Les zones de calcul ») : une zone par horloge, emboîtées comme les horloges. Avec les horloges d'occurrence, une zone est convexe dans le graphe instantané : aucun chemin n'en sort pour y revenir dans le même instant. C'est la condition d'un groupe dans la hiérarchie de `HIERARCHY-SPEC.md` (dépôt DirectedGraph) : une partie du graphe exécutable d'un bloc. Les zones forment donc une hiérarchie, la première.

Le découpage en boucles
:   Dans chaque zone, la partition en super-nœuds (`superNodes.hh`) : les signaux matérialisés, leurs composantes fortement connexes, un quotient sans cycle ; puis la fusion, qui réunit des boucles quand elle y gagne (`LOOPMERGING.md`, dépôt loop-splitting). C'est la hiérarchie d'implémentation de `LE-GROUPEMENT-HIERARCHIQUE.md` (faust-migration).

Le passage d'une zone à l'autre
:   Une boucle parcourt les instants d'une seule horloge. Toute boucle tient donc dans une zone, et le passage d'une zone à sa zone parente se fait selon la cadence de l'horloge, comme suit.

**Une cadence constante : une boucle séparée.** Une horloge de cadence N, celle d'un `upsampling`, a exactement N instants par instant du parent. Sa zone a ses propres boucles, sur N·count instants, et les indices se calculent : la vue de l'instant j de la région lit le tampon du parent à l'indice π(j) = j ÷ N ; la sortie de l'instant t du parent est la valeur d'indice fait(t) − 1 = N·t + N − 1. Les boucles de la région sont régulières, sur des tampons N fois plus longs.

**Une cadence périodique : presque aussi régulière.** Les instants d'un `downsampling` par N sont espacés de N ; seule leur position dans le premier bloc dépend du compteur, lu une fois par bloc. Ses boucles parcourent environ count ÷ N instants, et ses indices sont des pas de N. Précisément : la région tourne aux instants t du parent où t mod N vaut 0. Une phase φ, le nombre d'instants du parent déjà écoulés modulo N, gardée d'un bloc à l'autre, donne le premier instant de la région dans le bloc, o = (N − φ) mod N, et leur nombre, k = ⌈(n − o) ÷ N⌉ si n > o, 0 sinon, n étant le nombre d'instants du parent dans le bloc ; puis φ devient (φ + n) mod N. L'instant j de la région est l'instant o + j·N du parent. La sortie de l'instant i du parent est y à l'indice (i − o) ÷ N quand i ≥ o, et avant o la dernière valeur du bloc précédent, tenue.

**Une cadence variable : deux formes.** La demande d'un `ondemand` varie à l'exécution : sur un bloc, la région peut tourner 0 fois, quelques fois, ou à chaque instant, à des instants imprévisibles.

Forme emboîtée
:   La région ne forme pas de boucle à part : elle reste dans une boucle de son parent, sous un `if`, comme en mode scalaire. Elle lit ses entrées directement, `x[i]`, et écrit sa sortie, tenue, à chaque instant du parent. Elle est correcte dans tous les cas.

Forme compactée
:   La région a ses propres boucles, qui ne parcourent que ses instants, en trois étapes. Le parent repère les instants de la région : `idx[k] = i` pour chacun, et `done[i]` le nombre de ceux qui ont eu lieu ; ce sont les fonctions π et fait de `clocks.md`. La région tourne sur ses k instants, sans test, en lisant ses entrées par `x[idx[j]]`. Les sorties sont remises sur les instants du parent, `out[i] = y[done[i] − 1]`, ou la dernière valeur du bloc précédent quand `done[i]` est nul.

```cpp
k = 0;                                             // 1. les instants de la région
for (i = 0; i < count; i++) { if (h[i]) idx[k++] = i; done[i] = k; }
for (j = 0; j < k; j++) y[j] = … x[idx[j]] …;      // 2. la région, sur ses k instants
for (i = 0; i < count; i++)                        // 3. les sorties, tenues
    out[i] = (done[i] > 0) ? y[done[i] - 1] : last;
```

```tsv
	forme emboîtée	forme compactée
travail de la région	un test par instant du parent, le calcul aux instants demandés	le calcul aux seuls instants demandés, sans test
vectorisation du corps	non : il est sous un if, dans une boucle du parent	oui : ses boucles sont régulières
découpage du corps	non	oui : super-nœuds et fusion s'y appliquent
tampons en plus	aucun	deux tableaux d'indices, et les tampons de la région
lecture des entrées	directe	indirecte, par idx
récursion à travers la frontière	permise	interdite : la région et son parent forment une composante fortement connexe
```

**[D]** La forme emboîtée est celle par défaut : elle est correcte dans tous les cas, et elle est obligatoire quand une récursion traverse la frontière, la région et son parent dépendant alors l'un de l'autre à chaque instant. C'est la règle actuelle du mode `-vec`, où une boucle est une composante fortement connexe ; elle s'étend telle quelle. La forme compactée est une optimisation, à choisir quand la région est assez lourde pour gagner à être vectorisée ou découpée, et à mesurer comme les autres options de découpage.

**[D] Sa réalisation dans le prototype.** L'émetteur vectoriel du prototype (`-ls`) écrit ses boucles sans condition : ni `if` ni bloc emboîté. Une région emboîtée dans une de ses boucles demanderait de lui apprendre les conditions. La forme emboîtée y est donc réalisée, pour l'instant, par l'émission scalaire du programme entier, dont les zones sont des blocs emboîtés dans la boucle des échantillons ; c'est le repli que `-ls` pratique déjà pour ce qu'il ne couvre pas. Les régions entrent dans `-ls` dans l'ordre où elles n'y demandent pas de condition : l'`upsampling`, le `downsampling`, l'`ondemand` à demande de bloc (un test autour des boucles de la région, non dedans) et la forme compactée, faits, voir « État de l'implémentation ». La forme emboîtée à l'intérieur d'une boucle de `-ls` ne viendra qu'ensuite, si la mesure la réclame.

**Une demande au rythme du bloc.** Un cas sera à optimiser en premier : l'`ondemand` qui allume ou éteint des parties d'un programme plus gros, pour ne calculer que ce qui sert. Dans un synthé modulaire, de nombreux modules sont présents, et seuls quelques-uns sont utilisés. La demande vient alors d'un bouton ou d'une case à cocher : elle ne change qu'entre deux blocs, et le typage le sait (sa variabilité est celle du bloc). La région tourne alors à tous les instants du bloc, ou à aucun. Le test sort de la boucle : un module éteint ne coûte rien, ses sorties gardent leur dernière valeur, et un module allumé tourne en boucles pleines, sans indices, comme le reste du programme.

```cpp
if (h) {                                           // une fois par bloc
    for (i = 0; i < count; i++) y[i] = … x[i] …;  // la région, en boucles pleines
    last = y[count - 1];
} else {
    for (i = 0; i < count; i++) y[i] = last;       // ou rien, si la sortie est lue tenue
}
```

C'est la forme compactée dans son cas le plus simple, k vaut 0 ou count, sans tableau d'indices. La même sortie du test hors de la boucle vaut en mode scalaire.

C'est ce que le calcul permet. La réalisation suit l'ordre donné plus haut : `upsampling`, `downsampling`, la demande au rythme du bloc, la forme compactée ; d'ici là, l'émission scalaire.

# État de l'implémentation

Un prototype est en cours dans le dépôt `orlarey/faust-ondemand`, sur la branche `ondemand-master-dev`, au-dessus de `master-dev` `b5d30e19f`, où `master-dev-certification-9` a été fusionnée ; la branche `ondemand-prototype`, au-dessus de `master-dev-certification-7`, en garde l'historique d'avant le rebasage. Voici ce qui existe.

L'interpréteur de référence
:   Dans le dépôt de ce document, sous `interpreter/`. Il applique à la lettre les équations de `clocks.md` et de ce document, et en rejoue les tableaux, les lois et les exemples. C'est le juge des arbres que le compilateur propage, et ce sera celui des sorties du code généré.

Les tests de réponse impulsionnelle
:   Dans le prototype, `tests/impulse-tests/Make.od`. Chaque programme du corpus est enrobé dans une région, et sa réponse est comparée à une réponse déduite de sa référence. Six enrobages : trois pour `ondemand`, trois pour `upsampling` et `downsampling`, qui comparent une exécution à une fréquence d'échantillonnage avec une exécution à la fréquence double. Les six enrobages sont compilés et exécutés. La cible `clocks` compile les enrobages en vérifiant les règles d'horloge après chaque passe de la forme normale.

Le front-end des trois régions et de `interleaved`
:   Mots réservés, boîtes, typage, impression, schéma.

L'horloge dans les signaux
:   `Mem`, `Delay`, `Prefix`, `Fir`, `Iir`, `Irm`, `Waveform` et `WRTbl` portent leur horloge, qui est leur première branche ; la signature algébrique reçoit `Clock<T>`. Pour un programme sans région, le code émis est resté identique à celui de la base, sur 106 programmes et 13 jeux d'options.

La propagation d'`ondemand`
:   L'horloge courante, la sortie `Up` et la règle de la région. Les arbres propagés sont ceux de l'interpréteur. La propagation refuse encore `upsampling`, `downsampling` et `interleaved`.

Les règles d'horloge
:   Le compilateur les vérifie après la propagation et après la forme normale, et sur demande après chaque passe. L'horloge d'un groupe récursif est évaluée comme le dit « Les groupes récursifs » : un premier tour juge les définitions sous l'hypothèse de l'horloge racine et donne au groupe la plus profonde de leurs horloges ; un second tour, sous l'horloge trouvée, fait le contrôle de visibilité et est la dérivation. Chaque signal est jugé une fois par tour.

La cadence simplifiée en 1
:   Quand la forme normale simplifie la cadence d'une région en la constante 1, l'horloge de la région devient son parent, et la sortie disparaît avec elle : `ondemand(_')(_ <: ==)` est `_'`. La décision est prise sur les cadences, avant que l'horloge soit écrite : une fois écrite p, la sortie serait lue comme celle de p vers son propre parent.

L'obligation (clk)
:   Elle est lue sur le type de la demande dans la forme normale : son intervalle doit valoir pour tous les instants et tenir dans [0, 1]. La règle de la région d'`ondemand` écrit la cadence int(h), que la forme normale réduit à h quand h est entier. Quand la preuve échoue, la compilation échoue. Sont prouvés un bouton, une comparaison, un signal borné par `max(0) : min(1)`, la constante 0, et la bascule `(1-_)~_`. Sont refusés une entrée audio, un entier non borné, la constante 2. La bascule était refusée auparavant, son intervalle [0, 1] n'étant établi que sur l'horizon de l'analyse : un manque de l'analyse d'intervalles dans son traitement d'un `Iir` entier. `master-dev` l'a levé (`b5d30e19f`) : un `Iir` dont la définition tient à chaque échantillon garde sa borne.

Le code scalaire d'un `ondemand`
:   Le générateur `-lang ocpp`, en mode scalaire, compile la région d'un `ondemand` selon « Les zones de calcul ». Chaque horloge dérivée a une garde, une variable calculée une fois par échantillon à partir de sa cadence et de la garde de son parent ; le corps d'une zone est le bloc d'un `if` sur cette garde. La sortie `Up(c, y)` est une variable qui garde la dernière valeur calculée, affectée dans la région ; vue du parent c'est un signal comme un autre, qui peut y avoir sa ligne à retard. Une ligne à retard avance avec son horloge, et les lignes en anneau sont indexées par un compteur d'instants propre à l'horloge. Là où une opération de l'horloge c lit le passé d'un signal x d'une autre horloge, la vue est écrite, `Delay(c, x, 0)` : sa ligne est remplie aux instants de c. Le corpus enrobé rend ses réponses de référence dans les trois enrobages d'`ondemand` : deux copies du programme dans deux régions (104 programmes), une région qui s'exécute un échantillon sur deux (103), une région de cadence 1 (104, et le même code que sans région). Huit petits programmes couvrent ce que le corpus n'atteint pas : une région dans une région, un détour par un filtre du parent, une sortie retardée au dehors, un signal du dehors retardé dedans, un long retard, une récursion à travers la frontière, deux horloges, un bouton.

`interleaved`, par deux tampons de trame
:   `Unbraid` et `Braid` sont deux opérations de la signature. Chaque algèbre en hérite un sens tiré de leur définition : pour `Unbraid`, l'entrée retardée sur le parent ; pour `Braid`, l'une des sorties `Up(c, yⱼ)` choisie par un signal. Seules les algèbres qui construisent des termes les redéfinissent. Dans le prototype elles portent en plus la phase, le signal du parent qui numérote les instants d'une trame, un compteur modulo k que la règle écrit : `Unbraid(c, phase, x, j, k)` et `Braid(c, phase, y₀, …, yₖ₋₁)`. La cadence des trames se lit sur cette phase. Dans le code, chacune a un tampon de trame, un tableau de l'objet : un échantillon d'entrée y est écrit à chaque instant, à la case que nomme la phase ; la région traite la trame une fois par trame ; un résultat est lu à chaque instant. Il n'y a ni ligne à retard ni rotation. Six programmes le vérifient contre un modèle qui suit la définition : trames rendues telles quelles, trames renversées, deux entrées, un état dans le corps, des trames dans un `ondemand`, un `ondemand` dans le corps d'une trame.

Mesuré sur `interleaved(1, 1, par(i, k, _))`, en `-double`, avec g++ 13.3 `-O3`. La première écriture, par la définition (un retard par échantillon de trame, une sortie `Up` par résultat et une sélection par phase), est donnée pour comparaison :

| k | code émis, définition | code émis, tampons | par échantillon, définition (blocs de 4096 / de 64) | par échantillon, tampons (4096 / 64) |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 7 Ko | 4 Ko | 1,8 / 1,9 ns | 2,7 / 3,0 ns |
| 64 | 13 Ko | 6 Ko | 3,0 / 2,5 ns | 2,6 / 3,0 ns |
| 256 | 42 Ko | 12 Ko | 2,6 / 2,7 ns | 2,7 / 2,7 ns |
| 1024 | 159 Ko | 39 Ko | 5,6 / 11,4 ns | 3,4 / 3,0 ns |

Avec les tampons, le coût par échantillon ne dépend plus de la taille de la trame ni de celle des blocs, et le code émis est quatre fois plus petit pour k = 1024. Il reste proportionnel à k : le corps reçoit k signaux et en rend k, donc k affectations. Le coût plancher, près de 3 ns, vient surtout du compteur modulo k, une division par échantillon.

`upsampling` et `downsampling`
:   Les deux régions suivent la règle de la région, N étant un entier constant. La cadence d'un `upsampling` est N ; celle d'un `downsampling` est lue sur un compteur modulo N écrit sur l'horloge courante. La fréquence d'échantillonnage vue à l'intérieur, N fois celle du dehors ou celle-ci divisée par N, est portée par la propagation : elle appartient à la région, non à son horloge. Dans le code, la zone d'une subdivision est le corps d'une boucle `for (j < N)`, et les blocs sont réellement emboîtés : une sélection dans une subdivision est un `if` dans le `for`. Ce qui fait avancer un état, la rotation d'une ligne à retard ou un compteur d'instants, termine chaque itération de la boucle. Chaque zone d'une subdivision a sa boucle et son compteur d'instants : deux zones de rangs différents sont bien deux boucles successives. Le corpus enrobé rend ses réponses dans les trois enrobages prévus : un `downsampling` par 2 exécuté à la fréquence double (103 programmes), un `upsampling` par 2 comparé au programme seul à la fréquence double (103), un `downsampling` dans un `upsampling` (104). Huit petits programmes couvrent le reste : un état et une vue retardée dans un `upsampling`, la fréquence vue, un `ondemand` dans un `upsampling` et l'inverse, deux boucles pour une même horloge avec un filtre du parent entre elles.

Les autres générateurs et le mode OpenMP refusent encore un programme qui a une région.

Les horloges d'occurrence
:   Une horloge dérivée porte son occurrence, un numéro donné par la propagation à chaque application d'une région ; `-norm` l'affiche, `S.(h)#1`. L'interpréteur fait de même, et ses tests rendent les mêmes valeurs qu'avant, comme le corpus enrobé. Le rang vaut 0 pour tout signal de son horloge sur l'ensemble du corpus et des tests ; le compilateur le vérifie, et un rang non nul serait une erreur interne. Le report d'un signal d'une boucle à l'autre et les deux refus qui restaient ont été retirés : le passé d'un signal écrit dans deux `upsampling`, refusé auparavant, se compile et rend les valeurs de son modèle. Deux points de « Les zones de calcul » ne sont pas réalisés, sans effet sur les valeurs calculées : la sortie d'une sélection relue depuis sa propre horloge n'est pas réécrite en son signal, les deux zones qui en résultent étant de toute façon émises sous la même garde ; une opération sans mémoire reste dans une zone de son horloge.

Le mode vectoriel des régions
:   L'émetteur `-ls`, celui de `-vec`, compile l'`upsampling` en boucles séparées, comme le dit « Le mode vectoriel des régions ». Une boucle parcourt les instants d'une seule horloge, F·count par bloc, F étant le produit des facteurs des `upsampling` qui la contiennent ; le tampon d'un signal tient les instants de son horloge, M par échantillon. Une boucle lit un signal d'une horloge englobante à l'indice i ÷ (F/M), et la sortie Up(c, y) d'un `upsampling` par K lit y à l'indice K·i + K − 1. La sortie et le signal qu'elle fait sortir sont matérialisés, chacun sur son horloge. Un retard ne contraint plus le découpage quand il atteint la taille d'un bloc comptée en instants de son horloge, F fois la taille du bloc des échantillons. Une composante fortement connexe qui traverse une frontière, une récursion à travers la région, renvoie le programme à l'émission scalaire, de même que toute autre région (`ondemand`, `downsampling`, `interleaved`) ; une note en donne la raison. Le corpus enrobé `up`, un `upsampling` par 2, compilé sous `-vec`, rend ses 103 réponses : 79 programmes passent par `-ls`, 24 par l'émission scalaire, dont 11 parce qu'un affichage est dans la région, 4 pour une récursion de retard nul, et 9 pour ce que `-ls` ne couvre pas même sans région (`waveform`, table modifiable, `prefix`, fichier son, un seul super-nœud). Les enrobages `twin`, `half`, `down` et `updown` rendent aussi leurs réponses sous `-vec` (104, 103, 103, 104). Neuf programmes jumeaux, sans modèle, comparent bit à bit, en blocs de 32 et de 7, la sortie de `-vec` à celle de l'émission scalaire : un retard plus long qu'un bloc et plus court qu'un bloc de la région, une récursion à travers un tel retard, un long retard en anneau, un `upsampling` dans un `upsampling`, deux facteurs, trois sorties d'une région, un retard variable avec une table et une fonction ; et, par l'émission scalaire, une récursion à travers la région et un `downsampling`.

:   Le `downsampling` suit la cadence périodique de « Le mode vectoriel des régions » : par horloge, une phase, champ de l'objet, et en tête de bloc le premier instant o et le nombre k des instants de la région ; ses boucles parcourent k instants. Chaque horloge a ainsi son nombre d'instants dans le bloc (count, N·count, k, N·k…), sa capacité, qui dimensionne ses tampons (N fois celle du parent pour un `upsampling`, celle du parent divisée par N, arrondie au-dessus, pour un `downsampling`), et son compteur pour les anneaux ; les indices se composent en remontant les horloges, ce qui emboîte les deux régions dans n'importe quel ordre. La sortie garde sa valeur d'un bloc à l'autre dans un champ. Un `downsampling` est reconnu par l'occurrence de son horloge : la propagation note son facteur, que les réécritures de la forme normale ne perdent pas, alors qu'elles changent l'écriture du compteur. Le compteur de la cadence est encore calculé dans une boucle du parent, sans être lu : un coût à retirer. Sous `-vec`, l'enrobage `down` (un `downsampling` par 2 à la fréquence double) rend ses 103 réponses, dont 80 par `-ls`, et l'enrobage `updown` (un `downsampling` dans un `upsampling`) ses 104, dont 81 par `-ls` ; les autres passent par l'émission scalaire pour les mêmes raisons que dans l'enrobage `up`. Six jumeaux de plus comparent bit à bit le `downsampling` à l'émission scalaire : seul, avec un retard plus long que son bloc, avec un anneau, emboîté dans un `upsampling` et l'inverse, trois régions emboîtées, et une sortie qui fait sortir un signal du dehors ; l'`ondemand` reste à l'émission scalaire.

:   L'`ondemand` dont la demande h a la variabilité du bloc, un bouton ou une case à cocher, suit « Une demande au rythme du bloc » : en tête de bloc, la région reçoit k = h ? n : 0 instants, n étant ceux de son parent ; le test est hors des boucles, et une région éteinte a des boucles de longueur nulle, des lignes à retard immobiles. Son instant j est l'instant j de son parent ; sa sortie vaut y quand k > 0, et garde sinon sa valeur dans un champ. Une demande de la variabilité des échantillons garde l'émission scalaire, en attendant la forme compactée. Les trois régions s'emboîtent dans tous les ordres. L'enrobage `twin` du corpus, dont les deux demandes lisent une case à cocher, rend sous `-vec` ses 104 réponses, dont 81 par `-ls`. Il a montré un défaut, corrigé : une sortie qui fait sortir une constante ou un signal de contrôle rendait cette valeur même quand la région ne tournait pas, au lieu de la valeur tenue (et de même avant le premier instant d'un `downsampling`). Mesure, sur 16 modules de sept filtres saturés chacun, sous `ondemand` d'une case à cocher, en nanosecondes par échantillon (g++ 13.3, `-O3`, blocs de 256) :

```tsv
	0 module allumé	2 modules	16 modules
-vec, ondemand	2,8	23,2	170,1
-vec, les 16 calculés	161,2	161,5	158,7
scalaire, ondemand	8,2	16,9	100,3
scalaire, les 16 calculés	87,2	86,9	87,5
```

Un module éteint ne coûte presque rien sous `-vec`, le test étant hors des boucles, et le coût suit le nombre de modules allumés ; tout allumé, les régions coûtent 7 % de plus que le programme sans région. Le mode scalaire paie un test par région et par échantillon. Sur ce programme, `-ls` est plus lent que l'émission scalaire, avec ou sans région : c'est une question de l'émetteur, non des régions.

:   L'`ondemand` dont la demande varie à chaque échantillon prend la forme compactée de « Le mode vectoriel des régions ». La demande est matérialisée ; après sa boucle, un balayage des n instants du parent relève ceux de la région et compte ceux qui ont eu lieu, sans branchement : `idx[k] = i ; k += (h ≠ 0) ; done[i] = k`. La région tourne sur ses k instants, sans test ; son instant j est l'instant `idx[j]` de son parent, et sa sortie vaut `y[done[i] − 1]`, ou la valeur tenue tant que `done[i]` est nul. Chaque signal de la région reçoit une dépendance vers la demande, pour que ses boucles suivent le balayage ; une région emboîtée dans une région compactée a son prologue après ce balayage, dont elle compte les instants. Une récursion qui traverse la frontière forme une composante qui mêle deux horloges, et le programme garde l'émission scalaire, la forme emboîtée, comme le veut la règle [D] ci-dessus. Conformément à la règle [D], la forme compactée est une option, `-ls-compact` ; par défaut, un tel `ondemand` prend la forme emboîtée, l'émission scalaire du programme, et une note donne l'option. Seul `interleaved` reste entièrement à l'émission scalaire. L'enrobage `half` du corpus, dont la demande alterne à chaque échantillon, rend sous `-vec -ls-compact` ses 103 réponses, dont 80 par la forme compactée ; sous `-vec` seul, ses 103 réponses par la forme emboîtée. Neuf programmes jumeaux de plus comparent bit à bit la forme compactée à l'émission scalaire, emboîtée dans les autres régions et les contenant, et le banc différentiel en compte vingt-trois de plus, dont le détour par un filtre du parent.

La mesure confirme la règle. Une chaîne de sept filtres saturés sous un `ondemand` qui tourne un instant sur deux ou un sur huit, en nanosecondes par échantillon (g++ 13.3, `-O3`, blocs de 256) :

```tsv
	sans ondemand	un instant sur 2	un instant sur 8
forme emboîtée (émission scalaire)	4,8	4,6	1,1
forme compactée, blocs de 32	9,3	6,4	4,2
forme compactée, blocs de 256	14,8	8,4	2,3
```

Sur ce programme, `-ls` est déjà deux à trois fois plus lent que l'émission scalaire sans région, et la forme compactée ajoute le balayage, l'accès indirect et des boucles courtes quand la région a peu d'instants dans le bloc ; elle ne gagne nulle part. Elle gagnera quand la région se vectorise et que `-ls` bat l'émission scalaire sur son corps : le critère de choix, la mesure le donnera programme par programme.

Le regroupement des récursions
:   La passe `normalizeRecGroups` de la forme normale reçoit les sorties des régions comme frontières (« Les groupes récursifs ») : une référence qui traverse `Up` ou `Braid` ne réunit pas deux composantes, et une définition seule bouclée à travers une frontière garde son groupe. Une récursion qui traverse une région contenant elle-même une récursion, refusée auparavant par les règles d'horloge après cette passe pour les trois régions, se compile. Quatre programmes la vérifient contre leur modèle, en scalaire et sous `-vec`, à travers un `upsampling` (la récursion intérieure linéaire, puis non linéaire), un `ondemand` et un `downsampling`. L'ancienne implémentation (`FIR20`) refusait les mêmes programmes (« Incomparable clock environments »).

Le rebasage sur `master-dev`
:   Les 30 commits du prototype ont été rejoués au-dessus de `master-dev` `b5d30e19f`. Les conflits textuels étaient des listes de tests et le bloc des puissances entières, que `master-dev` a déplacé de la forme normale vers la forme de calcul. Deux conflits n'étaient pas textuels, et la compilation les a montrés : deux constructions que `master-dev` a ajoutées depuis faisaient un retard ou un FIR sans horloge. La normalisation d'un retard après la propagation des constantes prend l'horloge du retard reconstruit. Le FIR opposé que calcule la forme de calcul prend l'horloge du FIR dont il vient, et deux FIR ne sont appariés que s'ils comptent sur la même horloge. Chaque correction est placée dans le commit qui a donné son horloge à l'opération, pour que chaque commit se compile. Deux commits terminent la série : la bascule `(1-_)~_`, désormais prouvée, est une demande acceptée ; cinq sites que le lint du déterminisme a trouvés dans le code des régions calculent leurs opérandes dans des instructions séparées. Les portes passent, contre un binaire de la base construit propre : le code des 113 programmes du corpus est identique sur 13 jeux d'options (1469 compilations) ; celui des 2629 tests des bibliothèques sur 4 jeux d'options aussi, à quatre programmes près dont deux facteurs d'un produit sont permutés, ce qui donne les mêmes valeurs ; la suite d'impulsion échoue sur les mêmes 212 cibles que la base, toutes en simple précision ; les scripts, la canonicité, l'acceptation, la mémoire sous ASan et UBSan, le déterminisme entre g++ et clang (96 générations identiques) et le budget de temps de compilation (×1,00 à ×1,10) aussi ; les six enrobages du corpus rendent leurs réponses, en scalaire et sous `-vec`.

**Ce que les règles d'horloge ont trouvé.** Appliquées au corpus enrobé, elles ont révélé trois défauts du prototype, tous de la même espèce. L'identité d'une horloge est une identité d'arbre, et la cadence qu'elle porte est un signal, que chaque transformation réécrit comme les autres. Une transformation qui réécrit une occurrence d'une horloge et en laisse une autre intacte sépare donc une opération de sa région : l'opération porte l'ancienne horloge, sa sortie la nouvelle. Les trois cas étaient un repli de constantes fait sur un seul nœud pendant la propagation, et deux réécritures de la forme normale qui donnaient au nœud construit l'horloge du nœud d'origine au lieu de son image. Une cadence récursive les montre aussitôt, parce qu'une récursion est renommée à chaque réécriture. D'où une règle pour toute transformation : l'horloge d'un nœud construit est l'image, par cette transformation, de l'horloge du nœud dont il vient. Le même contrôle, étendu aux passes du générateur de code, en a trouvé deux autres avec `downsampling`, dont la cadence est un compteur récursif : une passe qui reconstruisait des retards avec l'horloge d'origine, et la propagation des constantes, qui prenait la vue d'une constante pour la constante elle-même, si bien que `1'` écrit dans une région était retardé sur l'horloge des échantillons.

Deux étapes antérieures, faites sur la branche `ccr-faae028d-7grw0l` de `grame-cncm/faust` au-dessus de `master-dev-certification-4`, n'ont pas d'autre suite. L'étape 1 (`dc1d83c1d`) était ce front-end, rejoué tel quel dans le prototype. L'étape 0 (`c3a3f794a`), une `ClockAlgebra` restreinte à trois niveaux et calculée à côté de la variabilité, n'est pas reprise : les règles d'horloge de ce document la remplacent.

# Décisions et questions

## Prises

- Les constantes et les sliders sont des signaux de l'horloge racine. Aucune opération à horloge n'y est écrite.
- Pendant les étapes des tables, un slider vaut sa valeur par défaut. Un générateur de table peut donc en lire un ; le compilateur actuel le refuse, c'est une extension.
- La cadence est visible dans la sortie et dans les opérations à horloge, qui s'écrivent avec parent · cadence.
- Dans la signature algébrique, l'horloge est une structure fixe `Clock<T>` dont les cadences sont des `T` ; la signature garde un seul paramètre.
- L'initialisation est traitée comme un tout : l'ensemble des tables, recensées sur tout le programme, ordonnées selon leurs dépendances par une règle déterministe, sous l'horloge racine.
- Les horloges naissent à la propagation, qui transporte une horloge courante. Deux règles la changent : celle de la région et celle de la table.
- Une table est une construction qui reçoit des circuits, sa taille et son générateur, et non une primitive qui reçoit des signaux. `rdtable(L, G)` rend un circuit à une entrée, `rwtable(L, G)` un circuit à trois entrées. La forme où la taille et le générateur arrivent par des fils disparaît.
- L'horloge du générateur dérive toujours de l'horloge racine. Quand une table est lue ou écrite dans une région, son contenu initial est calculé en dehors : la région ne commande que la lecture et l'écriture.
- L'horloge d'une table est identifiée par le circuit de la table, sa taille et son générateur. Son étape n'entre pas dans cette identité : c'est un attribut, attribué selon les dépendances quand la propagation de son générateur s'achève.
- La sortie d'une table est `Gen(T, g)`, qui collecte toutes les valeurs du générateur ; la taille de la table est la valeur de sa cadence pendant son étape.
- Deux opérations pour les deux tables : `ROTbl(L, gen)`, la table en lecture seule, un signal de l'horloge racine, sans horloge ; `WRTbl(k, L, gen, w, x)`, la table en lecture-écriture, une opération à horloge qui porte l'horloge courante ; son contenu initial est la sortie `Gen(T, g)` de son générateur.
- L'état d'une table en lecture-écriture appartient au contexte où elle est écrite : deux `rwtable` identiques sous deux horloges courantes sont deux tables.
- Une opération porte une horloge quand cette horloge ne se déduit pas de ses arguments.
- La sortie d'une région est un signal de l'horloge parente.
- La sortie rend la dernière valeur calculée par la région.
- Pas de sortie qui collecte en dehors des tables, donc pas de primitive `vectorize`.
- `interleaved(n, m, C)` est une primitive, pour le traitement par trames. Elle exécute C une fois par trame de k instants, avec une latence de k − 1. Deux opérations portent sa frontière : l'entrée `Unbraid(c, x, j, k)` et la sortie `Braid(c, y₀, …, yₖ₋₁)`, qui portent toutes deux la taille k de la trame. Leur sens est donné par leur équivalence avec un retard vu d'une sélection et avec `Up` ; elles se compilent par deux tampons de trame.
- La fréquence d'échantillonnage vue dans un `interleaved` est celle de l'extérieur.
- Le générateur d'une table voit la fréquence d'échantillonnage de la région où la table est écrite, bien que son contenu soit calculé en dehors de toute région. Une table donne accès aux premiers instants d'un signal, de manière absolue, là où un retard donne accès aux instants passés par rapport au présent : ce signal est un signal de la région, et suit sa fréquence. Une table en lecture seule a donc un exemplaire par fréquence vue, une table en lecture-écriture un exemplaire par occurrence.
- Le mot-clé de cette primitive est `interleaved` : une version de C qui travaille sur des signaux entrelacés. Ce n'est ni `interleave`, que `routes.lib` définit déjà, ni `framed`, le nom d'abord retenu.
- Une entrée vue d'un `upsampling` garde sa valeur pendant les N instants : il n'y a pas d'insertion de zéros, à la différence de l'implémentation précédente.
- Un index de table et le sélecteur de `switch` sont traités de même : une obligation de certification, et une saturation quand la preuve échoue.
- Dans le domaine d'horizon, chaque forme affine est écrite dans le temps de l'horloge de son signal ; seules la vue et la sortie convertissent.
- Le facteur N d'un `upsampling` ou d'un `downsampling` est un signal constant ; seule la demande d'un `ondemand` varie.
- Si la preuve qu'une cadence est un entier positif ou nul, et une sélection ou une subdivision pour une région du langage, échoue, la certification échoue : il n'y a pas de repli pour une cadence.
- Une région du langage est une sélection ou une subdivision. Le calcul définit les cadences mixtes, le langage n'en offre pas : elles s'écrivent par emboîtement d'une sélection dans une subdivision.
- Tant que la région n'a rien calculé, la sortie vaut 0. Il n'y a pas de sortie à valeur initiale explicite, qui serait à `Up` ce que `Prefix` est à `Mem` : `prefix` n'est presque jamais utilisé, et une telle sortie n'est pas indispensable.
- L'horloge du résultat d'une opération sans mémoire est la plus profonde de celles de ses arguments, qui doivent être compatibles ; sinon l'opération est refusée.
- La cadence 1 est neutre : une région de cadence constante 1 n'est pas une région, son corps est propagé sous l'horloge courante. Une sortie `Up(c, y)` n'est donc jamais écrite avec la cadence 1, ni sur l'horloge racine.
- Une horloge dérivée par une région porte son occurrence, l'application de la région à ses entrées. Deux horloges sont égales quand elles ont le même parent, la même cadence, comparée par identité d'arbre après mise en forme normale, et la même occurrence. Deux régions de même cadence ont les mêmes instants et deux horloges.
- Un générateur de table ne capture que des signaux de l'horloge racine. C'est la seule erreur d'horloge possible pour l'utilisateur ; les règles d'horloge la détectent à la propagation.
- Une fois la propagation réussie, les règles d'horloge vérifient un invariant que chaque transformation doit préserver ; sa vérification est une obligation de certification, et une violation est un défaut du compilateur.
- Une transformation réécrit toutes les occurrences d'une horloge de la même façon : l'horloge d'un nœud qu'elle construit est l'image de l'horloge du nœud dont il vient.
- Les projections d'un groupe partagent une horloge, la plus profonde de celles de ses définitions. Un groupe récursif ne porte pas d'horloge : c'est le `Mem` qui ferme sa boucle qui la porte, dès que cette boucle est effectivement lue.
- Deux récursions qui se lisent l'une l'autre à travers la sortie d'une région ne sont pas réunies en un groupe par la forme normale : elles sont sur deux horloges. Hors des régions, deux récursions emboîtées n'en forment qu'une.
- La demande d'un `ondemand` est un signal de l'intervalle [0, 1], entier ou flottant. Le compilateur vérifie cet intervalle, et convertit lui-même une demande flottante en entier : un bouton s'écrit directement. Quand l'intervalle n'est pas prouvé pour tous les instants, la compilation échoue. La bascule `(1-_)~_` est prouvée.
- En mode vectoriel, une boucle parcourt les instants d'une seule horloge et tient dans une zone. Une cadence constante ou périodique donne des boucles séparées ; un `ondemand` est emboîté par défaut, sous un `if` dans une boucle de son parent, et sa forme compactée est une optimisation, interdite quand une récursion traverse sa frontière.
- Les calculs sont rangés dans des zones par un ordonnancement en quatre étapes : placer, relier, ordonner, émettre. Une zone est un ensemble de calculs d'une même horloge exécutés d'un seul tenant ; vue de la zone qui la contient, elle compte pour un seul nœud.
- Chaque horloge a une seule zone : l'horloge d'une région étant celle de son occurrence, aucun chemin ne sort d'une horloge pour y revenir dans le même instant. La zone d'un signal est son horloge. Le rang, trouvé par des règles, est une vérification : il vaut 0 pour tout signal de son horloge.
- Spécifier d'abord ; l'implémentation dans `master-dev` attend sa bascule. Entre-temps, un prototype dans un dépôt à part éprouve la spécification.

## En attente

- L'écriture d'un exemple spectral à trames qui se chevauchent.
- Les règles du domaine d'horizon (encadrements, horizon d'une horloge, conversions de la vue et de la sortie) sont proposées ; elles sont à valider contre `HorizonAlgebra` lors de l'implémentation.
- Le mode vectoriel de `interleaved` (voir « Le mode vectoriel des régions »), et un critère, mesuré, pour prendre la forme compactée d'un `ondemand` dont la demande varie à chaque échantillon, aujourd'hui sous l'option `-ls-compact`.
- La primitive `switch(C₀, …, Cₘ₋₁)`, à introduire à terme, pour le code et pour l'intervalle de sa sortie. Même traitement : le calcul la définit par traduction (voir les exemples).

## Ouvertes

Aucune pour l'instant.
