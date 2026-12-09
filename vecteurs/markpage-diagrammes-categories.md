---
title: "markpage : diagrammes de catégories"
subtitle: "Constats et suggestions, 9 décembre 2026"
document-style: note-a4
language: fr
---

# Contexte

Ces remarques viennent de la rédaction de `signaux-vecteurs-v2.md`. Cette note contient cinq blocs `category` : deux triangles, deux carrés de naturalité et un diagramme à cinq objets avec deux équations.

Chaque point a été reproduit avec `@orlarey/markpage` 0.1.5 (le paquet servi par `npx` le 9 décembre 2026), sur des documents de test minimaux. Les blocs cités sont recopiés tels quels.

La première partie liste des anomalies : des écarts entre le guide et le comportement, ou des pertes silencieuses d'information. La seconde propose des extensions.

# État au 9 décembre 2026

Les versions 0.1.6 à 0.1.8 de markpage ont traité une partie de ces points.

- **0.1.6.** Corrige A1 à A5 et S7 (option `scale=`), ainsi qu'un aller-retour dessiné sur un seul trait.
- **0.1.7.** Empêche une légende de passer seule sur la page suivante.
- **0.1.8.** Fait deux choses :
  - elle estime la largeur des glyphes selon le type de caractère : la boucle `id` ne recouvre plus 𝒩 ;
  - elle réalise S1 avec des étiquettes LaTeX entre dollars, composées par MathJax. S2 est ainsi réglée pour les éléments étiquetés. Exemple :

```text
object Vn $\mathbb{V}_n$
pt : Vn -> Vm $\tilde{\pi}$
```

Restent ouverts : S3 (commutation modulo AC), S4, S5 et S6. Ils sont tranchés ci-dessous.

## Décisions pour S3 à S6

**S3, à réaliser.** L'annotation d'une équation est une étiquette LaTeX placée après l'équation, comme pour les flèches et les objets :

```text
φₘ . rκ = κt . φₙ $\equiv_{\mathrm{AC}}$
```

- **Contenu.** L'étiquette accepte tout LaTeX composable par MathJax (≡, ≅, ⇒, texte). Aucune liste fermée.
- **Vérification.** Elle reste celle de `=` : mêmes source et but pour les deux chemins. L'annotation est purement typographique et markpage ne vérifie pas l'équivalence.
- **Placement.** La marque se place au centre de la cellule, c'est-à-dire au barycentre des objets des deux chemins.
- **Cas dégénérés.** Si les deux chemins délimitent une cellule dégénérée (boucle), la marque se place près de l'objet commun.
- **Équation sans annotation.** Rien ne change : aucune marque.

**S4, à réaliser.** `(mono)` donne une queue sur la flèche (↣) et `(epi)` une double pointe (↠). `(iso)` donne ≅ au-dessus de la flèche, à côté de l'étiquette.

- Le symbole n'est plus ajouté à l'étiquette.
- C'est le nouveau rendu par défaut, sans option, car c'est la convention usuelle.
- Les marques se combinent avec une étiquette LaTeX : `m : A -> B (mono) $\iota$` donne une flèche à queue étiquetée ι.

**S5, reporté.** Aucune figure de l'étude n'en a besoin : la naturalité de φ s'exprime par ses composantes, avec deux carrés. La syntaxe envisagée reste `α : F => G`, pour F et G parallèles, avec vérification que F et G ont mêmes source et but.

**S6, reporté.** Les triangles et les carrés se placent bien automatiquement. Si une figure plus riche l'exige (cube, carrés accolés), la piste retenue combine trois réglages :

- des positions partielles sur une grille entière (`at X (i,j)`), les objets non fixés restant placés automatiquement ;
- une courbure par flèche (`bend left`, `bend right`) ;
- un côté d'étiquette par flèche.

La v2 utilise maintenant des étiquettes LaTeX pour π̃ et κ̃. Une tilde Unicode combinante reste mal placée sur une lettre grecque, car la police du texte ne sait pas la positionner. Il faut donc passer par une étiquette LaTeX.

# Anomalies

## A1. Identifiants : marques combinantes et primes refusées

Le guide (`markpage guide category`) écrit : « Identifiers are Unicode-aware — write subscripts as Unicode glyphs (`p₁`, `p₂`, `f̃`, `π₁`) […] The same applies to Greek, blackboard-bold, and primes. »

Or ces deux blocs sont refusés :

```text
f̃ : A -> B
f′ : A -> B
```

Le message est `morphism syntax: expected "name : Dom -> Cod [(mono|epi|iso)] [= path | by (args)]"`.

**Cause.** Dans `dist/viewer/viewer.js`, l'identifiant est reconnu par :

```text
[\p{L}][\p{L}\p{N}_]*
```

Cette classe exclut :

- les marques combinantes `\p{M}`, d'où le refus de `f̃` (f suivi de U+0303) ;
- le prime `′` (U+2032), qui est de catégorie `\p{Po}`.

Les indices et exposants modificateurs (`ₙ`, `ⁿ`, `ˢ`, catégorie `\p{Lm}`) passent, eux.

**Correction proposée.** Utiliser la classe

```text
[\p{L}][\p{L}\p{M}\p{N}_′″‴']*
```

Si l'apostrophe ASCII pose problème au parseur, ne garder que les primes Unicode.

**Contournement employé dans la v2.** Les noms voulus étaient `π*`, `κ⊕` ou `π̃`. Ils ont été remplacés par `πˢ` et `κˢ`.

## A2. Endomorphismes effacés sans avertissement

Une flèche dont la source est aussi le but n'est pas dessinée. Cela vaut pour l'identité comme pour n'importe quel endomorphisme. Ni le rendu ni `check` ne le signalent. Exemple :

```text
s : A -> A
f : A -> B
```

Ce bloc ne dessine que `f`.

Dans la v2, deux équations font intervenir `id` (`φ . ι = id`, `norm . φᴺ . vect = id`). Les figures correspondantes ne montrent pas cette flèche, et il a fallu l'expliquer dans le texte.

**Correction proposée**, au choix ou cumulativement :

- dessiner une boucle ;
- pour `id`, ne rien dessiner mais l'annoncer dans `check` (« endomorphisme non dessiné ») ;
- traiter `id` comme un symbole réservé, que l'on n'a pas à déclarer, puisque `id_A` existe dans toute catégorie.

## A3. Flèches parallèles fusionnées en présence d'une équation avec boucle

Deux flèches parallèles de même sens, seules, sont bien dessinées séparément. Elles fusionnent en un seul trait, avec les étiquettes superposées, dès que le bloc contient une équation dont un chemin passe par un endomorphisme :

```text
m  : A -> B
g  : A -> B
id : A -> A

g . id = g
```

Le même bloc sans l'équation donne deux flèches distinctes. C'est aussi le cas avec une équation sans boucle (`h . m = h . g`) ou avec un endomorphisme sans équation. Le défaut rejoint donc A2. Une hypothèse plausible, non vérifiée : la cellule dégénérée ferait basculer le rendu sur le repli dagre.

Deux flèches de sens opposés (`ι : 𝕊 -> 𝕍₁`, `φ : 𝕍₁ -> 𝕊`) sont, elles, dessinées séparément. Elles sont toutefois serrées l'une contre l'autre.

**Correction proposée.** Conserver l'écart des flèches parallèles dans ce cas aussi, et les écarter un peu plus pour un aller-retour.

## A4. Message d'erreur de `check` concaténé

Le rendu HTML présente bien l'erreur en liste : titre « Erreur category », puis un item par message, puis la source.

La sortie texte de `check` colle en revanche ces éléments sans séparateur :

```text
bloc en erreur : Erreur categoryligne 1: morphism syntax: expected "…", got "π* : A -> B"empty diagram — declare at least one morphism (`f : A -> B`)π* : A -> B
```

**Correction proposée.** Séparer le titre, chaque message et la source par « ; » ou par des retours à la ligne. Il faudrait aussi citer le caractère fautif, par exemple « caractère `*` non admis dans un identifiant ».

## A5. Erreur en cascade

Après une erreur de syntaxe sur la seule déclaration, `check` ajoute « empty diagram — declare at least one morphism ». C'est une conséquence de la première erreur, pas une seconde faute. Il suffirait de ne l'émettre que si aucune ligne n'est en erreur.

# Suggestions

## S1. Étiquette d'affichage distincte de l'identifiant

C'est la suggestion la plus utile. Le nom d'une flèche sert à la fois d'identifiant dans les équations et d'étiquette dans la figure. Une étiquette optionnelle, composée en mode mathématique, lèverait toutes les contraintes d'A1 :

```text
pistar : Vn -> Vm "\pi^{*}"
sem    : Vn -> Dn "[\![\cdot]\!]"
rk     : Vn -> Vm "\mathrm{red}_{\oplus}[\kappa]"
```

Il faudrait la même chose pour les objets, par une déclaration facultative :

```text
object Vn "\mathbb{V}_n"
```

## S2. Typographie homogène des objets

`𝕍ₙ`, `𝕍ᴺ`, `𝕍ᶜ`, `𝒟ⁿ`, `𝕊ⁿ` sont composés en Unicode, avec des glyphes tirés de polices de repli. Dans les figures de la v2, cela donne :

- un `ₙ` plus gras que le `𝕍` ;
- un `ᴺ` plus petit que le `ᶜ` ;
- un `𝒩` décalé vers le bas.

Composer les étiquettes par le moteur mathématique déjà utilisé pour `math` et `inference` (S1) réglerait le problème. À défaut, il faudrait imposer une police mathématique unique pour les nœuds et les étiquettes.

## S3. Commutation à une équivalence près

Dans la v2, un des carrés de naturalité ne commute que modulo associativité-commutativité. Aucun moyen ne permet de le dire dans le bloc. Proposition :

```text
φₘ . rκ = κˢ . φₙ  (mod AC)
```

La vérification de types reste la même. Le rendu placerait une marque `≡_AC`, ou le texte entre parenthèses, au centre de la cellule délimitée par les deux chemins.

Plus généralement, une annotation de cellule (`≅`, `⇒`, texte court) servirait aussi aux diagrammes qui commutent à isomorphisme près.

## S4. Forme des flèches pour mono, épi, iso

`(mono)`, `(epi)` et `(iso)` sont acceptés, mais le rendu ajoute `↣`, `↠` ou `≅` à côté de l'étiquette, et le trait reste ordinaire. La convention usuelle est différente :

- une queue sur la flèche pour mono (`↣`) ;
- une double pointe pour épi (`↠`) ;
- `≅` au-dessus de la flèche pour iso.

## S5. 2-cellules et transformations naturelles

Pour écrire qu'une famille φ est une transformation naturelle entre deux foncteurs, il faudrait une flèche double entre deux flèches parallèles :

```text
F : C -> D
G : C -> D
α : F => G
```

Elle se dessinerait comme une flèche `⇒` placée entre les deux arcs. Cela suppose A3 résolu.

## S6. Contrôle de la disposition

La disposition automatique convient aux triangles et aux carrés. Pour un cube de naturalité, deux carrés accolés ou un pentagone, il faudrait pouvoir fixer les positions sur la grille :

```text
at Vn (0,0)
at Vm (1,0)
```

Il faudrait aussi pouvoir choisir un côté d'étiquette ou une courbure par flèche (`bend left`).

## S7. Taille des figures

Les étiquettes des flèches sont nettement plus petites que le corps du texte : à peu près deux tiers de sa taille dans le style `note-a4`. Les figures occupent environ un quart de la largeur utile.

Deux options seraient utiles : une taille par défaut alignée sur le corps du texte, et un facteur d'échelle par bloc (`{scale=1.4}` dans l'info-string).

# Priorités

Du point de vue d'un auteur de notes mathématiques :

1. **A1 et S1.** Ensemble, ils suppriment tous les compromis de notation de la v2.
2. **A2 et A3.** Ce sont des pertes silencieuses d'information : la figure dit moins que le bloc. A3 ne se produit qu'avec une équation qui passe par un endomorphisme.
3. **S3.** C'est la plus utile pour la suite de l'étude, où la vectorisation produit beaucoup d'égalités modulo AC.
4. **S2 et S7.** Ce sont des questions de lisibilité.
5. **A4, A5, S4, S5, S6.** Elles sont confortables, mais non bloquantes.
