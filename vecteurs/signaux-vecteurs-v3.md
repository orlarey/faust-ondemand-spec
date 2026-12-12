---
title: Du langage des signaux au langage des vecteurs de signaux
subtitle: Consolidation expérimentale — version 3, 9 décembre 2026
date: 9 décembre 2026
document-style: note-a4
language: fr
---

# Évolutions depuis la version précédente

La version 2 a fixé le modèle : les deux langages, leurs traductions, les
lois structurelles, la chaîne des formes et l'algorithme de vectorisation.
Elle est désormais figée. La version 3 ne change pas ce modèle. Elle le
**confronte au compilateur réel** : un prototype de la vectorisation est
branché sur la forme normale scalaire que produit Faust, et l'on mesure, sur un
corpus de programmes, ce que la version 2 affirme ou laisse ouvert.

La version 3 corrige l'algorithme là où les mesures le montrent, et seulement
là. L'extension du langage (on-demand, horloges, éléments d'interface,
tables) est renvoyée à la version 4.

**Ajouts**

- La correspondance entre les constructeurs réels des signaux de Faust et le
  langage idéalisé de la version 2, avec la notion de **clé** d'un nœud, qui
  étend la tête.
- Le prototype : le dépôt qui l'accueille, son point d'insertion dans le
  compilateur, ses sorties, et la garantie qu'il ne modifie pas le code
  produit.
- Neuf hypothèses à tester, $(H_1)$ à $(H_9)$, chacune avec sa mesure et ce
  qui la réfuterait.
- Le corpus, les paramètres et l'ordre des campagnes de mesure.
- Une section « Mise en œuvre », qui décrit le prototype tel qu'il est
  écrit : options, traits de la forme normale réelle, régularisation
  réalisée, vérification du critère.
- Une section « Résultats » : les six campagnes, exécutées sur 245
  programmes, et le verdict sur chaque hypothèse.
- Des **tests à structure plantée** : 2 600 programmes vectoriels tirés au
  hasard, écrits en Faust voie par voie, dont on vérifie que la
  vectorisation retrouve les classes. Ils testent $(H_2)$ directement et
  donnent une première mesure de $(H_6)$.
- Une **conclusion** qui résume, sans le détail des mesures, ce qui est
  établi, ce qui a été corrigé et ce qui reste ouvert.
- Une **régularisation généralisée** (politiques `full`), qui réalise
  $(\mathrm{Reg}_@)$ et étend $(\mathrm{Reg}_e)$ aux positions des
  primitives, avec deux variantes : le joker et la descente.
- Le **remplissage par des zéros**, $(\mathrm{Reg}_0)$, réalisé avec un
  budget de zéros et mesuré sur le corpus réel et sur deux familles
  plantées de plus.

**Corrections de l'algorithme proposées par les mesures**

- En phase 2, ne découper que les classes dont un membre dépend d'un autre
  membre : la règle de la version 2 découpe aussi des classes qui n'en ont
  pas besoin.
- En phase 3, ranger les définitions d'un groupe fusionné dans l'ordre de
  ses projections.
- Appliquer la régularisation à toutes les collections (opérandes des
  classes de nœuds ⊕{}, positions des classes de primitives, sorties,
  définitions des groupes), avec $(\mathrm{Reg}_@)$, en refaisant
  l'unification après chaque relèvement ; à $d ≥ 1$, comparer les
  signatures avec un joker pour l'élément neutre, et régulariser par
  descente.
- Compléter les classes de sommes par $(\mathrm{Reg}_0)$, avec un budget de
  25 % de zéros.

**Points de la version 2 repris**

- La terminaison de l'alternance entre unification et régularisation, que la
  version 2 ne démontre pas.
- La hauteur utilisée en phase 2, que la version 2 qualifie de « définie avec
  les signatures » sans préciser.
- La canonicité de la vectorisation, affirmée sous une hypothèse de
  déterminisme qui reste à rendre précise.

# Objet

Cette note a trois buts :

1. **valider** l'algorithme de vectorisation de la version 2 sur des
   programmes réels, à l'aide du critère de correction qu'elle fournit ;
2. **régler** les paramètres que la version 2 laisse libres : la profondeur
   $d$ des signatures, la politique de régularisation, l'heuristique d'ordre ;
3. **mesurer** la régularité effectivement présente dans les programmes Faust,
   pour savoir si la forme normale vectorielle en tire parti.

Elle ne traite ni de la forme de calcul vectorielle au-delà de ce que les
mesures exigent, ni de la génération de code.

# Rappel des notations

Les notations sont celles de la version 2 ; son index des notations donne la
section qui définit chacune. Celles qu'emploie la présente note sont rappelées
ici.

| notation | signification |
| :--- | :--- |
| $S_{\mathrm{N}}$, $V_{\mathrm{N}}$, $V_{\mathrm{C}}$ | forme normale scalaire, forme normale vectorielle, forme de calcul vectorielle |
| 𝒮, ℰ, $\lvert 𝒮 \rvert$, $\lvert ℰ \rvert$ | nœuds et arcs du DAG de $S_{\mathrm{N}}$, leurs nombres |
| $\mathsf{hd}(s)$ | tête du nœud $s$ : son opération, sans ses données |
| $σ_d(s)$ | signature de profondeur $d$ du nœud $s$ |
| 𝒞, $C$, $\lvert C \rvert$ | partition de 𝒮 en classes, une classe, son nombre de membres |
| $Γ(\vec u)$ | rassemblement d'un tuple de nœuds : concaténation de classes suivie d'une réindexation |
| φ, norm, vect | aplatissement, normalisation scalaire, vectorisation |
| $(\mathrm{Reg}_{\mathrm{AC}})$, $(\mathrm{Reg}_e)$, $(\mathrm{Reg}_@)$, $(\mathrm{Reg}_0)$ | règles de régularisation |

Le **critère de correction** de la version 2 est
$\mathsf{norm}(φ(V_{\mathrm{N}})) = S_{\mathrm{N}}$. Comme $S_{\mathrm{N}}$
est représenté par des arbres partagés, c'est une comparaison de pointeurs.

# Du compilateur réel au langage idéalisé

## L'écart

Le langage idéalisé de la version 2 n'a que des constantes, des entrées, des
primitives, le retard, les nœuds n-aires de 𝒜 et les groupes récursifs. La
forme normale que produit `simplifyToNormalForm` (`normalize/normalform.cpp`)
contient d'autres constructeurs :

- des entiers et des réels de différentes tailles, et des conversions entre
  eux ;
- des éléments d'interface (curseurs, boutons, bargraphes) ;
- des tables (lecture, écriture, génération), des fichiers son, des fonctions
  étrangères ;
- des constructions propres au compilateur, comme la sélection `select2` ou
  les nœuds FIR et IIR que reconnaissent certaines passes ;
- des annotations sans effet sur les valeurs (attachement, bornes).

La vectorisation n'a pas besoin de comprendre ces constructeurs. Elle a
seulement besoin de savoir lesquels **peuvent partager un nœud vectoriel**.

## La clé d'un nœud

La condition (U) de la version 2 exige que les membres d'une classe aient la
même tête. Sur le compilateur réel, cela ne suffit pas : deux additions, l'une
entière et l'une réelle, ont la même tête mais ne peuvent pas former un seul
nœud vectoriel. On remplace donc la tête par une **clé** :

$$\mathsf{clé}(s) = \big(\mathsf{hd}(s),\; \mathsf{ty}(s)\big),$$

où $\mathsf{ty}(s)$ est la nature du nœud, entier ou réel, telle que le typage
du compilateur l'établit. Les signatures se calculent alors sur les clés au
lieu des têtes ; la condition (U) devient : les membres d'une classe ont tous
la même clé.

La clé est **extensible** par construction : la version 4 y ajoutera
l'horloge du nœud, puisque deux nœuds d'horloges différentes ne peuvent pas
être calculés par une même instruction vectorielle. Le prototype doit donc
traiter la clé comme une valeur opaque que l'on compare, et non comme une
tête codée en dur.

## Correspondance des constructeurs

Chaque constructeur réel reçoit l'un des trois statuts suivants.

| statut | constructeurs | traitement |
| :--- | :--- | :--- |
| feuille à données | constantes, entrées, éléments d'interface | comme Const et In : la donnée (valeur, numéro, chemin du curseur) est mise à part, la tête est le constructeur |
| primitive | opérations arithmétiques et logiques, conversions, `select2`, retards, constructeurs propres au compilateur sans effet de bord | comme ⋆ : la tête est le constructeur, avec ses paramètres non signaux ; les enfants sont les branches signaux |
| opaque | tables, fichiers son, fonctions étrangères, tout constructeur non classé | toujours un singleton : le nœud n'est jamais regroupé, mais ses enfants peuvent l'être |

Le statut **opaque** est la règle par défaut. Un constructeur inconnu du
prototype reste ainsi correct : il ne fait que perdre de la régularité. La
liste des constructeurs classés figure dans le code du prototype et dans la
section « Résultats ».

Les nœuds n-aires `sigSum` et `sigProd` de la forme normale correspondent aux
nœuds ⊕{} de la version 2, avec ⊕ égal à + et × respectivement.

# Le prototype

## Dépôt

Le prototype est développé dans le dépôt privé `orlarey/faust-vectoriel`,
et non dans `grame-cncm/faust`. Il est expérimental : il sert à mesurer, et
n'a pas vocation à être intégré tel quel au compilateur. La branche
`master-dev` de ce dépôt est un instantané de celle de `grame-cncm/faust` au
commit `b5d30e1` du 8 décembre 2026, sans son historique ; le prototype se
développe sur une branche à part. Les chemins de fichiers cités ci-dessous
sont ceux de l'arborescence du compilateur, communs aux deux dépôts.

## Point d'insertion

Le prototype s'insère juste après le calcul de la forme normale, dans
`ScalarCompiler::prepare` (`generator/compile_scal.cpp`), qui appelle
`simplifyToNormalForm`, et au point correspondant de
`InstructionsCompiler::prepare` (`generator/instructions_compiler.cpp`), qu'empruntent
les back-ends fondés sur le langage intermédiaire FIR. Il lit $S_{\mathrm{N}}$, calcule $V_{\mathrm{N}}$, vérifie
le critère de correction et écrit ses mesures. Il **ne modifie pas** le
programme transmis aux étapes suivantes : le code produit reste identique,
option active ou non. C'est la garantie « rien d'existant ne bouge » de la
version 2, appliquée à l'expérience elle-même.

Il est activé par l'option `-vsig` du compilateur et paramétré par d'autres
options pour la profondeur $d$, la politique de régularisation et l'ordre des
membres ; la section « Mise en œuvre » les décrit.

## Sorties

Pour chaque programme compilé, le prototype écrit :

- le verdict du critère de correction : vrai ou faux ;
- une ligne de mesures au format TSV (une colonne par mesure de la section
  suivante), pour l'agrégation sur le corpus ;
- sur demande, $V_{\mathrm{N}}$ sous forme textuelle, pour l'inspection et
  pour les tests de canonicité.

Un échec du critère n'est pas une mesure : c'est une erreur, de l'algorithme
ou du prototype. Le verdict est écrit dans la ligne de mesures, et
l'agrégation compte les échecs à part.

# Mesures

Les mesures portent sur un programme. Les campagnes les agrègent sur le
corpus.

| mesure | définition | ce qu'elle indique |
| :--- | :--- | :--- |
| $(M_1)$ correction | le critère $\mathsf{norm}(φ(V_{\mathrm{N}})) = S_{\mathrm{N}}$ est-il vrai ? | validité |
| $(M_2)$ compression | $ρ = \lvert 𝒞 \rvert / \lvert 𝒮 \rvert$, nombre de classes rapporté au nombre de nœuds | régularité trouvée : $ρ = 1$ signifie aucun regroupement |
| $(M_3)$ largeurs | distribution des largeurs $\lvert C \rvert$ des classes, pondérée par le nombre de membres | régularité exploitable par des instructions SIMD |
| $(M_4)$ routage | nombre de rassemblements $Γ$ qui ne sont pas un alignement parfait, par cause : duplication, désalignement, mélange de classes | coût du routage introduit |
| $(M_5)$ régularisation | nombre d'applications de chaque règle $(\mathrm{Reg}_…)$, nombre de zéros ajoutés par $(\mathrm{Reg}_0)$, nombre de tours de l'alternance unification et régularisation | coût et convergence de la régularisation |
| $(M_6)$ acyclicité | nombre de classes découpées par la phase 2, et largeur perdue | fréquence des chaînes |
| $(M_7)$ temps | temps de la vectorisation, rapporté à $\lvert 𝒮 \rvert + \lvert ℰ \rvert$ | complexité effective |
| $(M_8)$ familles | proportion des familles de l'option `-fam` contenues dans une seule classe | comparaison avec le regroupement existant |

# Hypothèses à tester

Chaque hypothèse est énoncée avec la mesure qui la teste et le résultat qui la
réfuterait.

| hypothèse | énoncé | mesure | réfutée si |
| :--- | :--- | :--- | :--- |
| $(H_1)$ validité | le critère de correction est vrai sur tout le corpus, pour toutes les valeurs des paramètres | $M_1$ | un seul échec |
| $(H_2)$ régularité | les programmes construits avec `par(i, n, …)` donnent des classes de largeur $n$ | $M_2$, $M_3$ | les largeurs restent petites devant $n$ |
| $(H_3)$ profondeur | $d = 0$ entrelace trop, $d = ∞$ aligne trop peu, et une petite valeur de $d$ réalise le meilleur compromis | $M_2$, $M_4$ selon $d$ | aucune valeur ne domine, ou la meilleure dépend fortement du programme |
| $(H_4)$ terminaison | l'alternance unification et régularisation termine, en un nombre de tours borné par la hauteur du DAG | $M_5$ | un tour de plus que la hauteur, ou une non-terminaison détectée par un plafond |
| $(H_5)$ chaînes | la phase 2 ne découpe de classes que dans des chaînes, comme celle de l'exemple 3 de la version 2 | $M_6$ | des découpages hors chaînes, avec perte de largeur notable |
| $(H_6)$ ordre | l'ordre descendant de la phase 3 est proche de l'ordre optimal | $M_4$ | sur les petits cas où l'optimum se calcule exhaustivement, un écart notable |
| $(H_7)$ canonicité | deux programmes de même $S_{\mathrm{N}}$ donnent le même $V_{\mathrm{N}}$, et deux exécutions donnent le même $V_{\mathrm{N}}$ | comparaison textuelle de $V_{\mathrm{N}}$ | une seule différence |
| $(H_8)$ complexité | le temps est quasi linéaire en $\lvert 𝒮 \rvert + \lvert ℰ \rvert$ | $M_7$ | une croissance nettement plus rapide |
| $(H_9)$ clé | la clé (tête, nature) suffit à rendre les classes vectorisables ; aucun autre attribut du typage n'est nécessaire | $M_1$ et inspection des classes | une classe uniforme selon la clé mais impossible à calculer par une seule instruction |

Pour $(H_7)$, on compare des écritures différentes d'un même programme, par
exemple un `par` et sa version développée à la main, ainsi que deux
exécutions avec des adresses mémoire différentes.

# Corpus

Le corpus a trois parties.

1. **Programmes synthétiques.** Un programme par phénomène de la version 2 :
   les trois exemples de la version 2 (gains dont le premier vaut 1, deux
   filtres de lissage, une chaîne) ; des bancs de filtres `par(i, n, …)` pour
   plusieurs valeurs de $n$ ; des routages par `route`, `<:` et `:>` ; une
   transposition ; un mélange d'opérations entières et réelles. Pour chacun,
   le $V_{\mathrm{N}}$ attendu est écrit à l'avance : c'est un test de
   non-régression du prototype.
2. **Les tests de réponse impulsionnelle du compilateur**
   (`tests/impulse-tests/dsp`, 113 programmes). Ils couvrent les
   constructeurs du langage, et leurs réponses de référence donnent un second
   contrôle, indépendant du critère de correction, lorsque la forme de calcul
   sera utilisée pour produire du code.
3. **Des programmes musicaux réels**, pris dans `examples/` : filtrage,
   réverbérations, spatialisation et ambisonie, modèles physiques. C'est là
   que $(H_2)$ et $(H_3)$ se jugent.

# Plan d'expérience

Les campagnes s'enchaînent dans cet ordre, chacune ne commençant que si la
précédente est concluante.

1. **Validité.** Corpus synthétique, puis corpus complet, avec les paramètres
   par défaut ($d = 1$, régularisation $(\mathrm{Reg}_{\mathrm{AC}})$ et
   $(\mathrm{Reg}_e)$ seulement). On teste $(H_1)$, $(H_4)$ et $(H_7)$.
2. **Profondeur.** On fait varier $d ∈ \{0, 1, 2, 3, ∞\}$ sur le corpus
   complet. On teste $(H_2)$ et $(H_3)$.
3. **Régularisation.** On active $(\mathrm{Reg}_@)$, puis $(\mathrm{Reg}_0)$
   avec plusieurs budgets de zéros. On mesure le gain en largeur contre le
   coût en calculs inutiles.
4. **Ordre.** Sur les programmes dont les classes sont petites, on compare
   l'ordre descendant à l'ordre optimal calculé exhaustivement. On teste
   $(H_6)$.
5. **Coût.** Mesures de temps sur les plus grands programmes, et sur des
   `par(i, n, …)` de $n$ croissant. On teste $(H_8)$.

$(H_5)$ et $(H_9)$ se jugent sur l'ensemble des campagnes.

# Points de la version 2 à reprendre

**Terminaison.** Un membre relevé par la régularisation devient un nouveau
nœud, dont les enfants peuvent s'unifier à leur tour. La version 2 ne
démontre pas que cette alternance termine. Le prototype plafonne le nombre de
tours et signale tout dépassement ; si $(H_4)$ est confirmée, la version 3
en donnera une preuve, vraisemblablement par récurrence sur la hauteur, chaque
tour ne relevant que des nœuds de hauteur strictement inférieure à celle du
tour précédent.

**Hauteur de la phase 2.** La phase 2 raffine les classes par la hauteur.
C'est la hauteur des nœuds dans le DAG de $S_{\mathrm{N}}$, définie dans la
sous-section « Têtes et signatures » de la version 2 : 0 pour une feuille, et
$1 + \max$ des hauteurs des enfants sinon. La précision « définie avec les
signatures » de la version 2 n'ajoute rien et doit être lue ainsi.

**Canonicité.** La version 2 demande que vect ne dépende ni des adresses des
nœuds ni d'un ordre de parcours non spécifié. Concrètement, la liste de
travail de l'unification, le choix du représentant de chaque classe dans
l'union-find et l'ordre des membres doivent être déterminés par l'ordre
canonique des nœuds de $S_{\mathrm{N}}$, celui qu'utilise déjà la forme
normale pour ranger les opérandes. Le prototype doit être écrit sous cette
contrainte dès le départ ; $(H_7)$ la vérifie.

# Découpage des versions

| version | objet |
| :--- | :--- |
| 2 (figée) | le modèle et l'algorithme, sur le noyau sans horloges |
| 3 (cette note) | consolidation expérimentale sur le même noyau : validation, réglage des paramètres, mesure de la régularité ; corrections de l'algorithme dictées par les mesures |
| 4 | extension du langage : on-demand et horloges, puis éléments d'interface et tables comme feuilles ou nœuds à part entière |

Pour la version 4, la seule exigence posée dès maintenant est celle de la
clé extensible : ajouter l'horloge à la clé doit suffire à rendre la
vectorisation correcte en présence d'horloges, sans refondre l'unification.

# Questions ouvertes

- **Nature des nœuds.** La nature entier ou réel suffit-elle dans la clé, ou
  faut-il distinguer aussi les tailles (32 ou 64 bits) ? $(H_9)$ le dira.
- **Retards.** Un retard d'amplitude variable et un retard d'amplitude
  constante ont la même tête. Faut-il les séparer dans la clé, parce que leur
  réalisation vectorielle diffère ?
- **Éléments d'interface.** Traités ici comme des feuilles à données, ils
  donnent des vecteurs de curseurs. Est-ce utile au code produit, ou faut-il
  les laisser scalaires ?
- **Représentation de $V_{\mathrm{N}}$.** Le prototype a besoin d'une
  représentation des termes vectoriels. Faut-il des arbres partagés comme
  pour les signaux, au prix de nouveaux constructeurs, ou une structure à
  part, propre au prototype ?

# Mise en œuvre

Cette section décrit le prototype tel qu'il est écrit, et les écarts avec ce
que prévoyaient les sections précédentes. Le code est dans
`compiler/transform/vectorize.cpp` du dépôt `orlarey/faust-vectoriel`, le
corpus et les scripts dans `tests/vectorize/`.

## Options

L'option `-vec` existe déjà dans Faust : elle choisit le mode vectoriel de la
génération de code. Le prototype emploie donc la famille `-vsig` :

| option | rôle |
| :--- | :--- |
| `-vsig` | active la vectorisation expérimentale |
| `-vsig-d <n>` ou `-vsig-d inf` | profondeur $d$ des signatures (1 par défaut) |
| `-vsig-reg <politique>` | `none`, `ac,e` (par défaut), `ac,e,ops`, `full`, `full,j`, `full,d` ou `full,j,d` : voir « Régularisation » ci-dessous |
| `-vsig-reg0 <β>` | active $(\mathrm{Reg}_0)$ avec un budget de zéros $β ∈ [0, 1]$ (0, c'est-à-dire inactive, par défaut) : voir « Régularisation » ci-dessous |
| `-vsig-order <ordre>` | `down` (l'ordre descendant de la version 2, par défaut) ou `slots` : voir « Ordre » ci-dessous |
| `-vsig-split <mode>` | `all` (la phase 2 de la version 2, par défaut) ou `chains` : voir « Phase 2 » ci-dessous |
| `-vsig-dump` | écrit $V_{\mathrm{N}}$ sous forme textuelle, précédée de la liste des classes découpées en phase 2 |
| `-vsig-tsv <fichier>` | ajoute au fichier une ligne de mesures |
| `-vsig-export <fichier>` | écrit $S_{\mathrm{N}}$, les nœuds relevés et les classes, sous une forme que relit l'évaluateur des tests plantés |
| `-vsig-order-keys <fichier>` | impose l'ordre des membres de chaque classe par une clé numérique par nœud : l'ordre planté des tests plantés |

## La forme normale réelle

Trois traits de la forme normale réelle comptent pour la vectorisation.

- **Les nœuds n-aires existent.** Les sommes et les produits de la forme
  normale sont des nœuds `SigSum` et `SigProd` à $k ≥ 2$ branches : ce sont
  exactement les nœuds ⊕{} de la version 2. Les additions et multiplications
  binaires qui subsistent sont regroupées en nœuds n-aires, en ne traversant
  que les nœuds à un seul parent, pour ne pas détruire le partage.
- **Les constantes sont des feuilles numériques.** Une constante n'est pas un
  nœud à part : c'est une feuille qui porte sa valeur.
- **Des nœuds IIR et FIR remplacent souvent les petits groupes récursifs.** Un
  filtre du premier ordre `+ ~ *(a)` devient un nœud IIR dont les branches
  sont l'entrée et les coefficients, et non un groupe récursif. Le prototype
  le traite comme une primitive : deux IIR de même ordre peuvent former un IIR
  vectoriel.

## Statuts et clé

| statut | constructeurs |
| :--- | :--- |
| feuille à données | constantes, curseurs, boutons, cases à cocher, entrées numériques, constantes et variables étrangères |
| entrée | `IN[c]` |
| primitive | opérations binaires autres que + et ×, retards (`@`, `mem`, `prefix`), `select2`, conversions, négation, IIR, FIR, `attach`, bornes, `frac`, et toutes les fonctions mathématiques (`sin`, `max`, `pow`…) |
| nœud ⊕{} | `SigSum`, `SigProd`, et les chaînes binaires de + et × |
| opaque | tables, fichiers son, fonctions étrangères, bargraphes, `enable` et `control`, tout autre constructeur |

La clé d'un nœud est le nom de son constructeur, son arité (l'ordre d'un IIR
ou d'un FIR en fait donc partie), le code de l'opération pour une opération
binaire, et la nature, entière ou réelle.

## Régularisation

Un membre isolé d'une collection, c'est-à-dire seul de sa classe, est
relevé quand la signature du nœud relevé est la signature majoritaire de la
plus grande classe de la collection. Les politiques diffèrent par les
collections traitées et les relèvements permis.

| politique | collections | relèvements |
| :--- | :--- | :--- |
| `none` | aucune | aucun |
| `ac,e` | racines (sorties, définitions des groupes), pendant l'unification | $u ↦ ⊕\{e_⊕, u\}$ |
| `ac,e,ops` | en plus, opérandes de chaque nœud ⊕{} et de chaque classe de nœuds ⊕{} | $u ↦ ⊕\{e_⊕, u\}$ |
| `full` | en plus, chaque position d'une classe de primitives | $u ↦ ⊕\{e_⊕, u\}$ et $u ↦ u@0$ |
| `full,j` | comme `full` | comme `full`, avec le joker |
| `full,d` | comme `full`, et par descente | comme `full` |
| `full,j,d` | comme `full,d` | comme `full,j` |

Les opérandes d'une classe de nœuds ⊕{} sont tous les opérandes de tous ses
membres ; une position d'une classe de primitives est l'ensemble des enfants
de ses membres à cette position. Un relèvement change les enfants d'un nœud
déjà classé : l'unification est refaite entièrement, et l'on recommence
jusqu'à ce qu'aucun relèvement ne s'applique.

- **$(\mathrm{Reg}_e)$.** Quand la plus grande classe est une classe de
  nœuds ⊕{} binaires, $u$ est relevé en $⊕\{e_⊕, u\}$. Un nœud ⊕{} du même
  opérateur n'est pas relevé, puisque la forme normale aplatirait le
  résultat ; un nœud ⊕{} d'un autre opérateur peut l'être ($0 + c·x$).
- **$(\mathrm{Reg}_@)$.** Quand la plus grande classe est une classe de
  retards dont la quantité est une constante, $u$ est relevé en $u@0$, avec
  une quantité nulle de la même nature. Tout nœud peut être relevé, y
  compris un nœud ⊕{}.
- **Joker.** À $d ≥ 1$, la signature de $⊕\{e_⊕, u\}$ contient celle de
  l'élément neutre, une constante : elle n'est la signature majoritaire que
  si l'autre opérande des membres est aussi une constante. Avec le joker,
  l'élément neutre s'accorde à tout opérande : si $σ_{d-1}(u)$ est la
  signature d'un opérande d'un membre majoritaire $m$, le nœud relevé reçoit
  les signatures de $m$.
- **Descente.** Dans une collection, des nœuds de même clé peuvent être dans
  des classes différentes parce qu'une voie, plus bas, est irrégulière ; le
  relèvement doit alors se faire à cette voie, qui n'est pas dans la
  collection. Avec la descente, ces nœuds forment, position par position,
  la collection de leurs enfants (pour des nœuds ⊕{}, celle de tous leurs
  opérandes), qui est régularisée à son tour, jusqu'à la profondeur $d$.

Trois règles assurent la terminaison et la validité. Un élément neutre
ajouté, un nœud relevé et l'opérande d'un nœud relevé ne sont jamais
relevés ; un même relèvement d'un même nœud est partagé entre ses créneaux.
Chaque créneau de $S_{\mathrm{N}}$ n'est donc relevé qu'une fois : le nombre
de relèvements est borné par le nombre d'arcs, de sorties et de définitions
de groupes, et l'alternance termine.

**$(\mathrm{Reg}_0)$.** La règle ajoute à une somme un terme $×\{0, v\}$
qui lui manque. Elle est réalisée sous deux formes, avec un budget de zéros
$β$ (option `-vsig-reg0`).

- **Dans une classe de sommes.** Après chaque unification, on calcule le
  **profil** de chaque classe de nœuds $+\{\}$ qui a au moins deux membres :
  pour chaque classe $K$ d'opérandes, le plus grand nombre d'opérandes de
  $K$ dans un membre. Chaque membre est complété jusqu'au profil. La classe
  n'est complétée que si le nombre de zéros ajoutés ne dépasse pas $β$ fois
  le nombre de créneaux de la classe complétée, c'est-à-dire la somme des
  nombres du profil multipliée par le nombre de membres.
- **Dans une collection.** Une somme $u$, seule de sa classe dans une
  collection dont la plus grande classe est une classe de sommes, est
  complétée jusqu'au profil des membres majoritaires de cette classe si
  elle reçoit alors leur signature, avec le même budget, compté sur la
  classe augmentée de $u$. Cette forme fait partie du relèvement ; elle
  n'existe qu'avec les politiques `full`.

Le terme ajouté est construit sur un **terme modèle** $×\{c, v\}$ de la même
classe $K$, pris dans un autre membre : un produit qui a une seule
constante $c$ et dont $v$, le multi-ensemble des autres opérandes, forme les
**partenaires**. Le terme ajouté est $×\{0, v\}$, où 0 a la nature de $c$ ;
c'est un nœud virtuel, marqué neutre pour la somme, qui entre dans la classe
du modèle à l'unification suivante. On prend d'abord, dans l'ordre des
membres, les modèles dont la somme n'a pas encore les partenaires : dans un
produit matrice-vecteur creux, ce sont les colonnes manquantes de la ligne.
Les opérandes de la somme sont ensuite rangés par classe, puis par premier
partenaire, de sorte que chaque zéro prend la place de sa colonne.

Trois gardes assurent la validité et la terminaison :

- aucun partenaire ne dépend de la somme complétée, sans quoi le terme
  ajouté ferait un cycle ;
- un terme qui contient un élément neutre ajouté par $(\mathrm{Reg}_e)$
  n'est pas un modèle ;
- une somme n'est complétée qu'une fois, et les termes ajoutés ne sont
  jamais relevés.

Le nombre de complétions est donc borné par le nombre de sommes, et
l'alternance termine encore.

## Simplification des réductions

Une réduction dont chaque voie prend exactement un opérande dans chacune des
mêmes classes est émise comme une opération voie par voie, avec un
rassemblement par classe : c'est la simplification par $(L_9)$, $(L_{10})$ et
$(L_7)$ de la phase 3 de la version 2.

## Ordre

L'ordre `down` est l'ordre descendant de la version 2. L'ordre `slots` le
complète sur un point : les créneaux d'un groupe fusionné, c'est-à-dire
l'ordre de ses définitions dans la concaténation, suivent l'ordre dans lequel
ses projections ont été rangées, au lieu de l'ordre de découverte des
groupes ; l'ordre est alors recalculé une seconde fois.

## Phase 2

On dit qu'une classe **contient une chaîne** quand l'un de ses membres est un
descendant strict d'un autre dans le DAG de $S_{\mathrm{N}}$, comme les deux
`sin` de l'exemple 3 de la version 2. Une telle classe est forcément dans une
composante cyclique du graphe des classes ; la réciproque est fausse.

Le mode `all` est la phase 2 de la version 2 : toute classe d'une composante
cyclique est découpée selon la hauteur de ses membres. Le mode `chains` ne
découpe que les classes qui contiennent une chaîne ; il est décrit, avec sa
justification, dans la section « Résultats ».

## Rassemblements

Chaque rassemblement $Γ$ émis est compté dans une seule catégorie, dans cet
ordre de priorité :

- **parfait** : il lit une seule classe, en entier et dans l'ordre ; c'est
  l'identité ;
- **duplication** : une même voie est lue plusieurs fois ;
- **mélange** : il lit plusieurs classes ;
- **permutation ou sélection** : il lit une seule classe, dans un autre ordre
  ou en partie.

## Le critère, tel qu'il est vérifié

Le prototype ne recalcule pas la normalisation complète de $φ(V_{\mathrm{N}})$.
Il vérifie le critère voie par voie, en suivant la preuve du théorème de
validité de la version 2 :

- une voie d'une primitive est reconstruite à partir des voies de ses
  arguments, lues à travers les rassemblements ; grâce au partage des
  arbres, elle doit être **le même pointeur** que le nœud de $S_{\mathrm{N}}$ ;
- une voie d'un retard relevé par $(\mathrm{Reg}_@)$ doit être la voie de $u$,
  et sa quantité l'élément neutre ajouté ;
- une voie d'un nœud ⊕{} donne le multi-ensemble de ses opérandes, lus à
  travers la réduction ; privé des éléments neutres ajoutés par
  $(\mathrm{Reg}_e)$, il doit être égal au multi-ensemble des opérandes du
  nœud de $S_{\mathrm{N}}$ : c'est la normalisation restreinte à ce que la
  régularisation ajoute et à l'ordre des opérandes ;
- un terme $×\{0, v\}$ ajouté par $(\mathrm{Reg}_0)$ est retiré, comme un
  élément neutre, du multi-ensemble de la somme qui le contient ; dans sa
  propre classe, sa voie est vérifiée comme celle d'un produit : elle doit
  être le produit de 0 et des voies de ses partenaires ;
- une voie d'une projection, lue dans un groupe fusionné, doit désigner la
  même projection de $S_{\mathrm{N}}$ : c'est le renommage $X ↦ X^{\flat}$,
  défait ;
- les sorties et les définitions des groupes, lues à travers leurs
  rassemblements, doivent être celles de $S_{\mathrm{N}}$.

Le vérificateur a été mis en défaut volontairement : une variable
d'environnement, `FAUST_VSIG_FAULT`, permute deux entrées d'une réindexation,
et le critère échoue alors (trois programmes synthétiques sur quatre ; le
quatrième permute deux opérandes d'une même somme, ce qui ne change pas la
sémantique). Le contrôle des retards relevés a été mis en défaut de même :
inversé volontairement, il échoue pour les 8 programmes, sur 40 de la famille
`irr-retard` des tests plantés, où $(\mathrm{Reg}_@)$ s'applique. Enfin,
un terme ajouté par $(\mathrm{Reg}_0)$ marqué volontairement non neutre fait
échouer le critère sur les deux programmes écrits pour tester la règle, une
matrice creuse $4 × 5$ et une famille de sommes de trois termes dont un
coefficient est nul.

## Mesures non réalisées

La mesure $(M_8)$, la comparaison avec les familles de l'option `-fam`, n'est
pas réalisée. L'écriture textuelle de $V_{\mathrm{N}}$ désigne les nœuds
opaques par leur clé, sans les imprimer : `ppsig` déplie le DAG sans partage,
et son temps est exponentiel sur certains programmes.

# Résultats

## Conditions communes

Les campagnes 1 à 6 ont été exécutées le 9 décembre 2026 avec le binaire
`Source commit: ddfd6b6ea` (dépôt `orlarey/faust-vectoriel`, branche
`ccr-2142cacb-x7mc69`). Toutes ont été refaites le même jour avec le binaire
`Source commit: d5ac26f24`, qui ajoute les politiques `full` : les mesures
des campagnes 1 à 6 sont identiques, programme par programme, à l'exception
des temps, et la canonicité est de nouveau vérifiée. Les mesures des
politiques `full` et des tests plantés sont celles de `d5ac26f24` ; les temps
rapportés pour la campagne 5 sont ceux de la première exécution. Le 10
décembre, tout a été refait avec le binaire `Source commit: 6f12ea79c`, qui
réalise $(\mathrm{Reg}_0)$ : sans l'option `-vsig-reg0`, les mesures du
corpus réel (campagnes `c1` à `c7`) et des 17 premières configurations des
tests plantés sont de nouveau identiques, programme par programme, temps
exceptés. Les mesures de $(\mathrm{Reg}_0)$ sont celles de `6f12ea79c`. La
commande est `tests/vectorize/run-all.sh` ;
l'agrégation est faite par `tests/vectorize/summarize.py`. Les mesures brutes,
une ligne par programme, sont copiées dans le dossier `vecteurs/v3-mesures/`
de ce dépôt.

Le corpus réel compte 245 programmes : les 113 tests de réponse
impulsionnelle et 132 programmes de `examples/`. Un seul,
`examples/generator/dx7.dsp`, est refusé par le compilateur lui-même, avec ou
sans `-vsig`. Les 244 autres totalisent $\lvert 𝒮 \rvert = 79\,460$ nœuds.

Chaque outil de contrôle a été mis en défaut une fois avant d'être cru :

- la comparaison des codes produits avec et sans `-vsig` détecte une
  différence quand on ajoute `-double` à l'une des deux compilations ;
- le vérificateur du critère échoue quand `FAUST_VSIG_FAULT` fausse une
  réindexation (section « Mise en œuvre ») ;
- la comparaison aux $V_{\mathrm{N}}$ attendus du corpus synthétique détecte
  une altération volontaire d'un fichier attendu ;
- la comparaison textuelle de deux $V_{\mathrm{N}}$, utilisée pour la
  canonicité, détecte la différence entre les ordres `down` et `slots` sur le
  banc `bank-4.dsp` ;
- les deux comparaisons, programme par programme, des mesures refaites avec
  `6f12ea79c` aux mesures précédentes (corpus réel et tests plantés)
  détectent une valeur altérée volontairement dans une ligne.

## Corpus synthétique

Les 13 programmes donnent le $V_{\mathrm{N}}$ attendu, et le critère est vrai
pour chacun. Les cas de la version 2 se retrouvent tels quels.

- **Exemple 1, gains constants.** Avec $d = 1$, l'entrée $I_0$, multipliée
  par un gain 1 que la forme normale a fait disparaître, est relevée par
  $(\mathrm{Reg}_e)$ en $1 × I_0$ : on obtient une seule classe de 4
  produits. Sans régularisation, $I_0$ reste isolée et la sortie est un
  mélange.
- **Exemple 1, gains réglés par curseurs.** Le gain de la première voie est
  une primitive (le `max`/`min` qui borne un curseur), non une constante :
  $(\mathrm{Reg}_e)$ ne s'applique pas, et la sortie est un mélange.
- **Exemple 2.** Les deux filtres de lissage deviennent un IIR vectoriel de
  largeur 2 ; avec une non-linéarité dans la boucle, un groupe récursif
  fusionné de largeur 2.
- **Exemple 3.** Avec $d = 1$, les deux `sin` ont des signatures différentes
  et ne sont pas unifiés. Avec $d = 0$, ils le sont, puis la phase 2 découpe
  la classe : c'est la chaîne de la version 2.
- **Bancs `par(i, n, …)`, $n = 2, 4, 8, 16$.** Un seul groupe fusionné de
  largeur $n$. Avec l'ordre `down`, ses créneaux sont rangés à l'envers et
  la sortie passe par une permutation ; avec l'ordre `slots`, toutes les
  réindexations sont l'identité.
- **Routage, transposition, diffusion.** La transposition est absorbée dans
  l'ordre des membres de la classe des entrées, sans aucune réindexation ; la
  diffusion `<:` donne une duplication ; deux voies que `route` envoie sur une
  même sortie donnent une réduction.
- **Natures mêlées.** Les opérations entières et réelles forment des classes
  distinctes.

## Campagne 1 — validité

Paramètres : $d = 1$, régularisation `ac,e`, ordre `down`, phase 2 `all`.

| mesure | valeur |
| :--- | :--- |
| programmes vectorisés | 244 |
| critère vrai | 244 |
| code produit identique avec et sans `-vsig` | 244 |
| classes | 28 376, soit $ρ = 0{,}357$ globalement |
| $ρ$ par programme | médiane 0,936 ; 130 programmes sur 244 ont $ρ < 1$ |
| programmes ayant une classe de largeur $≥ 4$ | 84 |
| membres dans une classe de largeur 1, 2, 3–4, 5–8, 9–16, $≥ 17$ | 27,2 %, 5,5 %, 10,2 %, 9,2 %, 7,2 %, 40,7 % |
| rassemblements | 38 328, dont 80,9 % parfaits ; duplication 4 137, mélange 691, permutation ou sélection 2 511 |
| réductions simplifiées voie par voie | 7 149 |
| régularisation | aucune application ; un tour d'unification |
| phase 2 | 137 classes découpées dans 37 programmes, 236 classes de plus |
| temps total | 0,34 s pour les 244 programmes ; au plus 20,7 ms |

Les plus fortes compressions sont celles des programmes construits autour
d'une matrice ou d'un banc : `matrix.dsp` ($ρ = 0{,}030$, classe la plus
large 64), `bells.dsp` (0,046 ; 100), `nfc_decoder.dsp` (0,061 ; 112),
`DNN.dsp` (0,065 ; 40), `reverb_designer.dsp` (0,071 ; 128), `fdnRev.dsp`
(0,089 ; 544).

## Campagne 2 — profondeur

Régularisation `ac,e`, ordre `down`, phase 2 `all`.

| $d$ | classes | $ρ$ global | $ρ$ médian | programmes à $ρ < 1$ | largeur 1 | largeur $≥ 17$ | rassemblements | parfaits | non parfaits | découpées en phase 2 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 24 120 | 0,303 | 0,818 | 168 | 21,8 % | 45,8 % | 30 141 | 72,6 % | 8 266 | 523 (+1 303) |
| 1 | 28 376 | 0,357 | 0,936 | 130 | 27,2 % | 40,7 % | 38 328 | 80,9 % | 7 339 | 137 (+236) |
| 2 | 34 367 | 0,433 | 1,000 | 118 | 35,2 % | 34,3 % | 49 199 | 86,6 % | 6 573 | 72 (+123) |
| 3 | 37 700 | 0,474 | 1,000 | 111 | 39,5 % | 30,8 % | 55 635 | 88,2 % | 6 573 | 60 (+107) |
| ∞ | 44 956 | 0,566 | 1,000 | 103 | 49,4 % | 26,9 % | 69 506 | 89,3 % | 7 441 | 24 (+24) |

Le critère est vrai pour les 244 programmes à chaque profondeur. Quand $d$
croît, la compression baisse et la part des rassemblements parfaits monte,
de façon monotone. Aucune valeur ne domine les autres sur tous les critères ;
mais à partir de $d = 2$ plus de la moitié des programmes n'ont plus aucun
regroupement ($ρ$ médian égal à 1), et à $d = 0$ la phase 2 doit défaire une
grande partie de ce que l'unification a fait (1 303 classes ajoutées, pour 267
classes découpées qui contiennent une chaîne sur 523). Le nombre absolu de
rassemblements non parfaits est minimal pour $d = 2$ et $d = 3$, mais il
s'applique alors à moins de regroupements.

## Campagne 3 — régularisation

| politique | $(\mathrm{Reg}_{\mathrm{AC}})$ et $(\mathrm{Reg}_e)$ appliquées | nœuds ajoutés | classes | rassemblements parfaits |
| :--- | ---: | ---: | ---: | ---: |
| `none` | 0 | 0 | 28 376 | 30 989 |
| `ac,e` | 0 | 0 | 28 376 | 30 989 |
| `ac,e,ops` | 8, dans 5 programmes | 16 | 28 376 | 30 977 |

À $d = 1$, la régularisation des collections racines ne s'applique jamais
dans le corpus réel : la situation de l'exemple 1 (un gain 1 effacé par la
normalisation, dans une sortie par ailleurs régulière) ne s'y présente pas.
Elle ne s'applique qu'à $d = 0$ : 39 relèvements dans 9 programmes, dont 28
dans `math.dsp`, avec deux tours d'unification au plus. Étendue aux opérandes
(politique `ops`), elle relève 8 opérandes, tous à l'intérieur d'un même
nœud ⊕{}, dans `DNN.dsp`, `churchOrgan.dsp`, `marimbaMIDI.dsp`, `zitaRev.dsp`
et `modulations.dsp`, sans changer le nombre de classes ; le relèvement dans
la collection des opérandes d'une classe ne s'applique jamais dans le corpus
réel. La politique `ops` est en revanche indispensable à deux programmes
synthétiques. Dans le mélangeur `canon/b-par.dsp`, $\sum_i a_i x_i$ avec
$a_4 = 1$, l'entrée $I_3$ reste sans elle hors de la classe des produits.
Dans le banc de la campagne 5 avec $n = 1\,024$, le coefficient de la voie 900
vaut exactement 1 : la forme normale efface le produit, l'entrée $I_{900}$
reste seule, et la somme de chaque voie devient une réduction ; avec `ops`,
$I_{900}$ est relevée en $1 × I_{900}$ au second tour, et la somme redevient
une opération voie par voie.

**Régularisation généralisée.** Les politiques `full` ont été appliquées au
corpus réel, sous le contrôle du code produit (`CHECKCODE`).

| d | politique | relèvements | dont en retard | tours (max) | classes | ρ | programmes avec une classe de largeur ≥ 4 | rassemblements parfaits |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `ac,e` | 0 | 0 | 1 | 28 376 | 0,357 | 84 | 80,9 % |
| 1 | `full` | 15 | 1 | 2 | 28 372 | 0,357 | 84 | 80,7 % |
| 1 | `full,j,d` | 167 | 1 | 3 | 27 991 | 0,351 | 86 | 80,1 % |
| 0 | `ac,e` | 39 | 0 | 2 | 24 120 | 0,303 | 106 | 72,6 % |
| 0 | `full` | 1 494 | 73 | 4 | 24 273 | 0,294 | 122 | 70,7 % |

Le critère est vrai pour les 244 programmes dans les cinq cas, et le code
produit est inchangé. À $d = 0$, la descente n'a pas de profondeur où
descendre : `full,d` donne exactement `full`. À $d = 1$, `full` ne change
presque rien ; `full,j,d` relève des voies dans 55 programmes, retire 423
classes et en ajoute 38 (au plus 5 dans un programme, `jprev.dsp`, où des
voies relevées ne rejoignent aucune classe). Le gain se concentre dans
`virtualAnalog.dsp` et `virtualAnalogLab.dsp` (128 classes de moins chacun)
et `virtual_analog_oscillators.dsp` (65), dont la largeur maximale passe de
9 à 15 et de 4 à 6. La part des rassemblements parfaits baisse un peu : les
voies relevées entrent dans des classes plus larges, mais au prix de
permutations. À $d = 0$, la politique `full` relève beaucoup plus (1 494
relèvements, dont 1 421 par $(\mathrm{Reg}_e)$) et donne une classe de
largeur ≥ 4 à 16 programmes de plus.

La première version de `full` relevait aussi les éléments neutres ajoutés et
les opérandes des nœuds relevés. À $d = 0$, le critère était faux pour 41
programmes (un nœud $⊕\{e', e\}$ n'est pas neutre, et sa voie, la constante
0, n'est pas un opérande de $S_{\mathrm{N}}$), et le plafond de 1 000 tours
était atteint dans 62 programmes. Le vérificateur et le plafond ont donc
chacun détecté le défaut qu'ils devaient détecter ; la règle de terminaison
de la section « Mise en œuvre » le corrige.

**Remplissage par des zéros.** $(\mathrm{Reg}_0)$ a été appliquée au corpus
réel avec la politique `full,j,d` à $d = 1$, sous le contrôle du code
produit, pour quatre budgets $β$. Une réduction est **uniforme** quand
toutes ses voies ont la même forme ; $(\mathrm{Reg}_0)$ vise les réductions
qui ne le sont pas.

| β | zéros | sommes complétées | programmes | réductions voie par voie | autres réductions | dont non uniformes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 6 942 | 1 078 | 102 |
| 0,1 | 5 | 3 | 2 | 6 942 | 1 078 | 99 |
| 0,25 | 38 | 20 | 4 | 6 942 | 1 078 | 96 |
| 0,5 | 282 | 261 | 39 | 6 996 | 1 012 | 92 |
| 1 | 310 | 265 | 40 | 6 997 | 1 011 | 91 |

| β | classes | rassemblements | dont duplications | rassemblements parfaits |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 27 991 | 37 561 | 4 147 | 30 081 |
| 0,1 | 27 991 | 37 561 | 4 147 | 30 081 |
| 0,25 | 27 991 | 37 561 | 4 147 | 30 079 |
| 0,5 | 27 969 | 37 647 | 4 343 | 29 946 |
| 1 | 27 969 | 37 648 | 4 350 | 29 943 |

Le critère est vrai pour les 244 programmes et le code produit est inchangé
dans les quatre cas. Jusqu'à $β = 0{,}25$, la règle est rare et fait ce
qu'on attend d'elle : dans `oneSourceToStereo.dsp`, `DNN.dsp`,
`nfc_decoder.dsp` (32 zéros dans 16 sommes) et `marimbaMIDI.dsp`, elle rend
uniformes 6 réductions qui ne l'étaient pas, sans changer ni les classes ni
les rassemblements, à deux permutations près. À partir de $β = 0{,}5$, elle
s'applique dans 39 programmes, le plus souvent à des sommes
complétées d'un seul zéro (64 dans `vocoder.dsp`, 18 dans `brightOrgan.dsp`).
54 réductions deviennent des opérations voie par voie, 22 classes
disparaissent, et la largeur maximale de `vocoder.dsp` passe de 18 à 65 ;
mais les termes ajoutés lisent les partenaires d'autres voies, ce qui
ajoute 196 duplications et retire 135 rassemblements parfaits, et chaque
zéro est un produit calculé pour rien. Au-delà de $β = 0{,}5$, presque rien
ne change : les sommes que le budget admet encore sont rares.

## Campagne 4 — ordre

L'ordre `slots` rend parfaits 18 rassemblements de plus que l'ordre `down`
(31 007 contre 30 989), autant de permutations en moins, et ne change rien
d'autre. Sur les bancs synthétiques, il supprime toutes les permutations. La
comparaison avec l'ordre optimal calculé exhaustivement n'a pas été faite.

## Phase 2 et chaînes

Une classe contient une chaîne quand l'un de ses membres est un descendant
strict d'un autre (section « Mise en œuvre », « Phase 2 »).

À $d = 1$, sur les 137 classes découpées, 97 contiennent une chaîne. Les 40
autres n'en contiennent pas : elles sont découpées seulement parce qu'elles
appartiennent à la même composante cyclique qu'une classe qui en contient
une. Dans `filterBank.dsp`, par exemple, une somme et un produit contiennent
une chaîne, et une négation et un autre produit, de 3 membres chacun, sont
découpés avec eux sans nécessité.

La variante `-vsig-split chains` ne découpe, dans une composante cyclique,
que les classes qui contiennent une chaîne, recalcule les composantes, et
recommence. Une composante cyclique sans aucune chaîne est découpée
entièrement, comme dans la version 2. Chaque tour ajoute des classes, puisque
les membres d'une classe qui contient une chaîne ont au moins deux hauteurs ;
le procédé termine donc, et son résultat est acyclique.

| phase 2 | classes découpées | dont avec chaîne | classes ajoutées | classes | rassemblements | parfaits |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `all` (version 2) | 137 | 97 | 236 | 28 376 | 38 328 | 80,9 % |
| `chains` | 98 | 97 | 173 | 28 313 | 38 214 | 80,8 % |

Le seul découpage sans chaîne qui subsiste est celui d'une composante
cyclique qui ne contient aucune chaîne, dans `jprev.dsp`. Le
critère reste vrai pour les 244 programmes.

## Campagne 5 — coût

Bancs `import("stdfaust.lib"); process = par(i, n, *(0.1 + 0.001 * i) : + ~
(*(0.5 + 0.0001 * i) : ma.tanh));`, avec $d = 1$.

| $n$ | $\lvert 𝒮 \rvert$ | $\lvert ℰ \rvert$ | classes | temps (µs) | µs par nœud ou arc |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 162 | 176 | 12 | 736 | 2,18 |
| 32 | 322 | 352 | 12 | 1 268 | 1,88 |
| 64 | 642 | 704 | 12 | 2 106 | 1,56 |
| 128 | 1 282 | 1 408 | 12 | 2 877 | 1,07 |
| 256 | 2 562 | 2 816 | 12 | 5 451 | 1,01 |
| 512 | 5 070 | 5 632 | 11 | 6 226 | 0,58 |
| 1 024 | 10 148 | 11 262 | 12 | 17 313 | 0,81 |

Jusqu'à $n = 256$, chaque rôle du banc donne une classe de largeur $n$ :
12 classes, quel que soit $n$. À $n = 512$ et $n = 1\,024$, des valeurs des deux
suites de coefficients coïncident ; les constantes égales sont partagées par
la forme normale, et les deux classes de coefficients, qui ont alors des
membres communs, n'en font plus qu'une (largeur 972 pour $n = 512$). À
$n = 1\,024$, la voie 900 isole de plus une entrée (campagne 3) ; avec la
politique `ops`, le banc retrouve 11 classes, pour un temps du même ordre
(21,6 ms).

Sur le corpus réel, le temps par nœud ou arc des programmes de plus de 2 000
nœuds et arcs ne dépasse pas 2,4 µs, dans aucune campagne. Chaque temps est
celui d'une seule exécution : d'une exécution complète des campagnes à
l'autre, les temps d'un même programme varient jusqu'à un facteur 2, sans
que les autres mesures changent. La décroissance du temps par nœud ou arc
entre $n = 16$ et $n = 256$ vient du coût fixe de la vectorisation.

## Campagne 6 — canonicité

Les 244 programmes ont été vectorisés deux fois, avec $V_{\mathrm{N}}$ écrit
sous forme textuelle : aucune différence. Les deux paires du dossier
`tests/vectorize/canon/` donnent chacune le même $S_{\mathrm{N}}$ et le même
$V_{\mathrm{N}}$ : un banc de trois filtres écrit avec `par` et développé à la
main ; un mélangeur écrit avec `par` et `:>`, et comme une somme explicite
dans un autre ordre.

## Tests à structure plantée

Les campagnes précédentes mesurent ce que la vectorisation trouve, sans
savoir ce qu'elle devrait trouver. Les tests plantés renversent la
démarche : on tire au hasard un programme vectoriel $V$, on l'écrit en Faust
voie par voie, et l'on regarde si la vectorisation de la forme normale
scalaire retrouve les classes de $V$.

### Méthode

**Le programme planté.** $V$ est un DAG de nœuds vectoriels ; chaque nœud est
une **classe plantée**, de largeur connue $n$. Les opérations sont les
entrées, les constantes, le produit par une constante, le produit et la
somme de deux vecteurs, les fonctions `sin`, `cos` et `tanh`, le retard par
une constante, le filtre `+ ~ *(c)`, la récursion non linéaire
`+ ~ (*(c) : tanh)` avec un couplage éventuel des voies, et la réduction de
$b$ voies consécutives par une somme. Chaque arc porte un rassemblement :
identité, permutation, diffusion d'une voie, duplication ou sélection. Le
générateur (`tests/vectorize/plant/plant.py`) écrit $V$ en Faust, une
définition par voie, de sorte que la structure vectorielle n'est visible
que dans les valeurs.

**Les voies retrouvées.** Le compilateur écrit $S_{\mathrm{N}}$, les nœuds
relevés et les classes (`-vsig-export`). Un évaluateur
(`tests/vectorize/plant/evalsn.py`) calcule chaque nœud de $S_{\mathrm{N}}$
sur 12 échantillons d'entrées aléatoires ; le générateur calcule de même
chaque voie de $V$. Une voie plantée est retrouvée dans le nœud de
$S_{\mathrm{N}}$ de même empreinte numérique et de clé attendue. Les sorties
de $S_{\mathrm{N}}$ doivent être celles de $V$ : c'est un contrôle de
l'évaluateur et de la forme normale, indépendant du critère.

**Statut d'une classe plantée**, hors entrées et constantes, sur les voies
dont dépend une sortie :

- **exacte** : ses voies forment exactement une classe trouvée ;
- **incluse** : elles sont dans une seule classe trouvée, plus large ;
- **coupée** : elles sont réparties entre plusieurs classes ;
- **absente** : une voie au moins n'est pas un nœud de $S_{\mathrm{N}}$ de la
  clé attendue, parce que la forme normale l'a réécrite.

On appelle **retrouvées** les classes exactes ou incluses, rapportées aux
classes présentes (non absentes).

**Réécritures à éviter.** Les premiers essais ont fait apparaître les
réécritures de la forme normale qui détruisent une structure plantée : la
distribution $c·(a + b)$, la collecte $c_1 x + c_2 x$, la factorisation
$x y + x$, $x·x$ en $\mathrm{pow}(x, 2)$, $x + x$ en $2x$, la sortie des
constantes hors des retards et des filtres ($(c x)@k ↦ c·(x@k)$), la
fusion des retards ($x@j@k ↦ x@(j+k)$), et l'aplatissement des chaînes de
$+$ et de $×$. Le générateur les évite : il interdit certains enfants à
chaque opération, exige que les deux opérandes d'une somme ou d'un produit
ne dépendent d'aucune entrée commune, voie par voie, et n'apparie un vecteur
avec lui-même que par une permutation sans point fixe. Ce sont des faits sur
la forme normale réelle : un programme qui les contient n'a pas, après
normalisation, la structure qu'il a écrite.

**Familles.** Treize familles de 200 programmes chacune, graines 1 000 à
1 199 : 2 600 programmes, 32 466 classes plantées, dont 9 040 hors entrées et
constantes, et $\lvert 𝒮 \rvert = 241\,902$ nœuds au total. Les onze
premières familles (2 200 programmes, 25 977 classes plantées, dont 7 147
hors entrées et constantes) ont servi aux 17 premières configurations ; les
deux dernières ont été ajoutées pour $(\mathrm{Reg}_0)$, et l'ajout ne change
pas les programmes des onze autres.

| famille | contenu |
| :--- | :--- |
| aligne | largeurs 2 à 16, 3 à 6 couches, rassemblements identité |
| permute | la moitié des arcs permutés |
| diffusion | diffusions, duplications et sélections |
| recursif | filtres et récursions, la moitié couplées |
| reduction | réductions de 2 à 4 voies |
| mele | toutes les opérations, 2 à 4 structures de largeurs différentes, sorties mélangées |
| profond | 10 à 25 couches |
| large | largeurs 32 et 64 |
| irregulier | un coefficient sur deux vaut exactement 1 sur une voie : la forme normale efface le produit |
| irr-somme | une somme sur deux n'a pas de second opérande sur une voie |
| irr-retard | un retard sur deux vaut 0 sur une voie : $x@0 = x$ |
| irr-zero | sommes de trois produits par des constantes, $c_1 x_1 + c_2 x_2 + c_3 x_3$ ; dans une somme sur deux, $c_3$ vaut 0 sur une voie : la forme normale efface le terme |
| matrice | produits matrice-vecteur $A x$, $A$ carrée de taille 3 à 16, 15 % de coefficients nuls, au moins deux non nuls par ligne |

Les familles irregulier, irr-somme et irr-retard plantent exactement les
situations de $(\mathrm{Reg}_e)$ et de $(\mathrm{Reg}_@)$ ; irr-zero et
matrice, celles de $(\mathrm{Reg}_0)$.

**Ordre planté.** Pour juger l'ordre de la phase 3, chaque programme est
vectorisé une seconde fois avec l'ordre des voies de $V$ imposé aux membres
de chaque classe (`-vsig-order-keys`), et l'on compte de la même façon les
rassemblements non parfaits. L'ordre planté n'est pas l'ordre optimal : il
reproduit les permutations que le générateur a placées sur les arcs. C'est
une référence naturelle, et un majorant de l'optimum.

La commande est `tests/vectorize/plant/run-plant.sh` (21 configurations) ;
l'agrégation est faite par `tests/vectorize/plant/report.py`, et
`tests/vectorize/plant/compact.py` donne une ligne par programme. Les
tableaux par famille et les lignes par programme sont copiés dans le
dossier `vecteurs/v3-mesures/plant/` de ce dépôt.

### Validité

Dans les 21 configurations, les 2 600 programmes sont compilés, le critère
est vrai pour chacun, avec l'ordre heuristique comme avec l'ordre planté, et
les sorties de $S_{\mathrm{N}}$ sont égales à celles de $V$ : 109 200
vectorisations sans échec. Refaites avec le binaire qui réalise
$(\mathrm{Reg}_0)$, les 17 premières configurations donnent, pour les onze
premières familles, exactement les mesures précédentes, programme par
programme, temps exceptés. Le temps de vectorisation des 2 600 programmes est
de 1,5 à 3,4 s par configuration ; les plus longs ont été mesurés pendant
qu'une autre campagne occupait la machine.

Les sections qui suivent, jusqu'à « L'ordre » inclus, portent sur les onze
premières familles et les 17 premières configurations.

### Familles régulières

Pour les huit familles sans irrégularité, et dans les 17 configurations,
toutes les classes plantées présentes sont retrouvées, aucune n'est coupée,
et aucune n'est absente. Avec $d = 1$, 90,6 à 100 % sont exactes selon la
famille ; les autres sont incluses dans une classe plus large, le plus
souvent parce que deux classes plantées de même clé et de même largeur
n'ont pas d'arc qui les distingue (famille mele, 9,4 % incluses). La part
des classes incluses croît quand $d$ diminue : 21,6 % dans la famille mele à
$d = 0$, contre 9,4 % à $d = 1$.

### Familles irrégulières

Chaque case donne les parts de classes exactes, coupées et absentes.

| configuration | irregulier | irr-somme | irr-retard |
| :--- | ---: | ---: | ---: |
| $d = 1$, `none` | 59,7 / 19,0 / 21,3 | 71,3 / 12,1 / 16,6 | 64,3 / 17,3 / 18,5 |
| $d = 1$, `ac,e` | 78,7 / 11,1 / 10,2 | 71,3 / 12,1 / 16,6 | 64,3 / 17,3 / 18,5 |
| $d = 1$, `ac,e,ops` | 80,1 / 10,4 / 9,5 | 71,3 / 12,1 / 16,6 | 64,3 / 17,3 / 18,5 |
| $d = 1$, `full` | 81,0 / 10,4 / 8,6 | 71,3 / 12,1 / 16,6 | 86,1 / 6,7 / 7,1 |
| $d = 1$, `full,j` | 81,0 / 10,4 / 8,6 | 86,1 / 7,3 / 6,6 | 86,1 / 6,7 / 7,1 |
| $d = 1$, `full,d` | 95,2 / 2,3 / 2,5 | 71,3 / 12,1 / 16,6 | 93,1 / 3,0 / 4,0 |
| $d = 1$, `full,j,d` | 95,2 / 2,3 / 2,5 | 100,0 / 0,0 / 0,0 | 93,1 / 3,0 / 4,0 |
| $d = 0$, `ac,e` | 86,4 / 3,4 / 10,2 | 85,4 / 3,3 / 11,3 | 69,2 / 12,1 / 18,5 |
| $d = 0$, `full` | 97,1 / 0,5 / 2,5 | 100,0 / 0,0 / 0,0 | 95,0 / 0,6 / 4,0 |

Une voie irrégulière rend sa classe absente (la forme normale l'a réécrite)
et coupe les classes qui en dépendent (leurs signatures à $d = 1$ voient la
différence). La régularisation de la version 2, appliquée aux seules
collections racines, ne corrige que la famille irregulier, et en partie.
Chaque extension corrige une famille :

- $(\mathrm{Reg}_@)$ (`full`) corrige la famille irr-retard ;
- le joker corrige la famille irr-somme : la voie $a_j$ sans second
  opérande n'a, à $d = 1$, la signature de $a + b$ qu'à condition que
  l'élément neutre s'accorde à $b$ ;
- la descente corrige la famille irregulier : la voie $1·x_j$, réduite à
  $x_j$, ne se voit qu'un niveau plus haut, dans une fonction $\cos(x_j)$
  dont la signature diffère de celle des $\cos(c·x_i)$, et c'est à la
  position de ces `cos` qu'il faut relever.

Avec les deux, $d = 1$ atteint presque les résultats de $d = 0$, sans en
avoir l'entrelacement excessif sur les familles régulières. Les absences
résiduelles (0,4 % de toutes les classes plantées) ont deux causes : une voie
isolée qui partage sa classe avec d'autres membres de la collection, et que
le décompte par classe ne voit donc pas isolée (dans une somme dont une voie
est $x_2 + x_5$ au lieu de $x_2@3 + x_5$, $x_2$ est une entrée comme $x_5$) ;
et quelques réécritures de la forme normale que le générateur n'évite pas
(la voie n'existe dans $S_{\mathrm{N}}$ sous aucune clé).

### Toutes configurations

| d | régularisation, ordre, phase 2 | exactes | incluses | coupées | absentes | retrouvées |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 1 | `ac,e` | 91,7 | 2,6 | 2,7 | 3,0 | 97,2 |
| 0 | `ac,e` | 90,1 | 5,9 | 1,3 | 2,6 | 98,7 |
| 2 | `ac,e` | 91,4 | 2,1 | 3,6 | 3,0 | 96,3 |
| ∞ | `ac,e` | 91,1 | 2,1 | 3,8 | 3,0 | 96,1 |
| 1 | `none` | 90,6 | 2,6 | 3,2 | 3,7 | 96,7 |
| 1 | `ac,e,ops` | 91,8 | 2,6 | 2,6 | 2,9 | 97,3 |
| 1 | `ac,e`, `slots` | 91,7 | 2,6 | 2,7 | 3,0 | 97,2 |
| 1 | `ac,e`, `chains` | 91,7 | 2,6 | 2,7 | 3,0 | 97,2 |
| 0 | `ac,e,ops` | 90,3 | 5,9 | 1,2 | 2,6 | 98,8 |
| 1 | `ac,e,ops`, `slots`, `chains` | 91,8 | 2,6 | 2,6 | 2,9 | 97,3 |
| 1 | `full` | 93,4 | 2,6 | 1,9 | 2,1 | 98,1 |
| 0 | `full` | 93,5 | 5,9 | 0,1 | 0,4 | 99,9 |
| 1 | `full,j` | 94,3 | 2,6 | 1,6 | 1,5 | 98,4 |
| 1 | `full,d` | 94,8 | 2,6 | 1,1 | 1,5 | 98,9 |
| 1 | `full,j,d` | 96,6 | 2,6 | 0,3 | 0,4 | 99,6 |
| 0 | `full,d` | 93,5 | 5,9 | 0,1 | 0,4 | 99,9 |
| 1 | `full,j,d`, `slots`, `chains` | 96,6 | 2,6 | 0,3 | 0,4 | 99,6 |

Les parts sont en pour cent des 7 147 classes plantées, sauf « retrouvées »,
rapportée aux classes présentes.

### L'ordre

| d | régularisation, ordre, phase 2 | Γ non parfaits, heuristique | Γ non parfaits, ordre planté | heuristique pire | heuristique meilleure |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 1 | `ac,e` | 4 382 | 5 310 | 125 | 726 |
| 0 | `ac,e` | 4 401 | 5 293 | 118 | 727 |
| 2 | `ac,e` | 4 391 | 5 326 | 123 | 726 |
| ∞ | `ac,e` | 4 408 | 5 343 | 123 | 726 |
| 1 | `none` | 4 432 | 5 338 | 125 | 708 |
| 1 | `ac,e,ops` | 4 380 | 5 308 | 125 | 726 |
| 1 | `ac,e`, `slots` | 4 090 | 5 310 | 24 | 796 |
| 1 | `ac,e`, `chains` | 4 382 | 5 310 | 125 | 726 |
| 0 | `ac,e,ops` | 4 396 | 5 290 | 118 | 729 |
| 1 | `ac,e,ops`, `slots`, `chains` | 4 088 | 5 308 | 24 | 796 |
| 1 | `full` | 4 308 | 5 246 | 124 | 731 |
| 0 | `full` | 4 251 | 5 166 | 117 | 742 |
| 1 | `full,j` | 4 293 | 5 229 | 123 | 732 |
| 1 | `full,d` | 4 268 | 5 224 | 124 | 744 |
| 1 | `full,j,d` | 4 225 | 5 174 | 123 | 742 |
| 0 | `full,d` | 4 251 | 5 166 | 117 | 742 |
| 1 | `full,j,d`, `slots`, `chains` | 3 933 | 5 174 | 22 | 812 |

Les deux dernières colonnes comptent les programmes où l'ordre heuristique
donne plus, ou moins, de rassemblements non parfaits que l'ordre planté. Les
rassemblements comptés comprennent la diffusion de la quantité d'un retard à
toutes les voies (par exemple `C8[1,1,1,1]`), que le prototype range parmi
les duplications ; elle est la même dans les deux ordres.

L'ordre heuristique donne moins de rassemblements non parfaits que l'ordre
planté (4 382 contre 5 310 à $d = 1$) : il absorbe dans l'ordre des membres
des classes une partie des permutations que le générateur a placées sur les
arcs. Il fait pourtant pire que l'ordre planté dans 125 programmes, dont 35
de la famille recursif. L'ordre `slots` réduit ces cas à 24, et à 0 dans la
famille recursif : ce sont les créneaux des groupes fusionnés, rangés dans
l'ordre de découverte, que l'ordre planté range dans l'ordre des
projections. Avec toutes les corrections, il reste 22 programmes, dans les
familles mele (4), profond (11) et large (7).

### Le remplissage par des zéros

Les configurations 18 à 20 ajoutent $(\mathrm{Reg}_0)$ à la politique
`full,j,d`, à $d = 1$, avec les budgets 0,1, 0,25 et 0,5 ; la configuration
21 l'ajoute, avec le budget 0,25, à la politique `ac,e`. Dans la famille
irr-zero, une voie où $c_3 = 0$ rend absente la classe plantée des produits
$c_3 x_3$, et la somme de cette voie n'a que deux termes : la réduction n'est
pas uniforme. Dans la famille matrice, toutes les classes plantées sont
exactes, même sans $(\mathrm{Reg}_0)$ ; ce sont les réductions qui ne sont
pas uniformes, une ligne de $A$ n'ayant pas le même nombre de termes non
nuls que les autres.

| β | irr-zero : exactes, incluses, coupées, absentes | irr-zero : réductions non uniformes | matrice : réductions uniformes | zéros ajoutés : irr-zero, matrice, onze autres familles |
| ---: | :--- | ---: | ---: | :--- |
| 0 | 65,4 / 28,1 / 0,0 / 6,5 | 87 sur 186 | 15 sur 215 | 0, 0, 0 |
| 0,1 | 68,9 / 30,5 / 0,4 / 0,3 | 4 sur 161 | 45 sur 215 | 83, 158, 4 |
| 0,25 | 69,0 / 30,6 / 0,4 / 0,0 | 0 sur 160 | 212 sur 215 | 87, 2 248, 41 |
| 0,5 | 69,0 / 30,6 / 0,4 / 0,0 | 0 sur 160 | 215 sur 215 | 87, 2 281, 65 |

Les parts de la famille irr-zero sont en pour cent de ses 1 343 classes
plantées hors entrées et constantes ; la ligne $β = 0$ est la configuration
15 (`full,j,d`).

Avec $β = 0{,}25$, $(\mathrm{Reg}_0)$ corrige les deux familles :

- dans la famille irr-zero, les 87 classes absentes sont retrouvées (49
  exactes, 33 incluses), et toutes les réductions deviennent uniformes ; 26
  deviennent même des opérations voie par voie. Cinq classes de produits
  deviennent coupées, un cas qui n'a pas été analysé ;
- dans la famille matrice, 212 réductions sur 215 deviennent uniformes : la
  somme $\sum_k a_{jk} x_k$ de chaque ligne reçoit un terme $0 · x_k$ pour
  chaque coefficient nul, à la place de sa colonne, et le produit $A x$
  devient une seule réduction de même forme sur toutes les voies. Le budget
  0,1 ne suffit pas, puisqu'il est inférieur à la proportion de
  coefficients nuls (15 %).

La forme dans une collection n'ajoute rien ici : avec `ac,e`, les zéros et
les statuts des deux familles sont exactement ceux de la configuration 19.
Sur les onze autres familles, les statuts des classes plantées ne changent
pas jusqu'à $β = 0{,}25$ ; à $β = 0{,}5$, 4 classes exactes deviennent
incluses. Les rassemblements non parfaits passent de 4 225 à 4 232 à
$β = 0{,}25$. Sur les treize familles, avec `full,j,d`, les classes absentes
passent de 1,3 % à 0,3 % des 9 040 classes plantées.

## Bilan des hypothèses

| hypothèse | verdict | appui |
| :--- | :--- | :--- |
| $(H_1)$ validité | confirmée sur le corpus | critère vrai dans les 18 campagnes sur le corpus réel (4 392 vectorisations), pour les 7 bancs sous trois politiques, pour les 13 programmes synthétiques, et pour les 109 200 vectorisations des tests plantés ; seule la première version de `full` l'a mis en défaut, à juste titre |
| $(H_2)$ régularité | confirmée | bancs : une classe de largeur $n$ par rôle jusqu'à $n = 256$, puis deux classes de coefficients réunies par le partage des constantes ; programmes réels : jusqu'à 544 (`fdnRev.dsp`) ; tests plantés : toutes les classes des familles régulières retrouvées, dans les 21 configurations ; avec $(\mathrm{Reg}_0)$, les produits matrice-vecteur creux deviennent des réductions uniformes |
| $(H_3)$ profondeur | confirmée dans sa forme, à nuancer | compromis monotone, sans valeur dominante ; $d = 1$ est la plus grande profondeur qui laisse un regroupement à plus de la moitié des programmes ; tests plantés : $d = 0$ inclut plus de classes plantées dans des classes plus larges (5,9 % contre 2,6 %), $d ≥ 2$ en coupe plus (3,6 % contre 2,7 %) ; avec le joker et la descente, $d = 1$ rattrape $d = 0$ sur les familles irrégulières |
| $(H_4)$ terminaison | confirmée, démontrée pour `full` | au plus 2 tours avec `ac,e` et `ops`, au plus 4 avec `full` ; le plafond de 1 000 n'est atteint que par la première version de `full`, qui relevait les éléments neutres ; avec la règle de terminaison, chaque créneau est relevé au plus une fois, ce qui borne le nombre de tours ; la borne par la hauteur reste à démontrer |
| $(H_5)$ chaînes | réfutée en partie | 40 découpages sur 137 hors chaînes, pour une perte faible (63 classes sur 28 376) ; la variante `chains` les supprime sauf un |
| $(H_6)$ ordre | non réfutée, test partiel | comparé à l'ordre planté, majorant de l'optimum : l'heuristique fait mieux au total (4 382 rassemblements non parfaits contre 5 310) mais pire dans 125 programmes sur 2 200 ; 24 avec l'ordre `slots`, 22 avec toutes les corrections ; la comparaison exhaustive n'est pas faite |
| $(H_7)$ canonicité | confirmée sur l'échantillon | 244 programmes deux fois, deux paires |
| $(H_8)$ complexité | confirmée | temps par nœud ou arc borné (au plus 2,4 µs), de $n = 16$ à $n = 1\,024$ et sur le corpus réel |
| $(H_9)$ clé | non réfutée | $M_1$ partout vrai ; l'inspection des classes reste à faire |

## Corrections du prototype

Les erreurs suivantes du prototype, et non de l'algorithme, ont été trouvées
pendant les campagnes et corrigées avant les mesures rapportées ici :

- `-vsig-reg none` activait la régularisation, parce que l'option était
  analysée en cherchant la lettre `e` ; les valeurs des options sont
  désormais vérifiées exactement ;
- l'écriture textuelle de $V_{\mathrm{N}}$ imprimait les nœuds opaques avec
  `ppsig`, qui déplie le DAG sans partage ; 16 programmes dépassaient le
  délai de 120 s du compilateur. Les nœuds opaques sont maintenant désignés
  par leur clé ;
- la première version de la politique `full` relevait les éléments neutres
  et les opérandes des nœuds relevés (campagne 3) ;
- la première version de $(\mathrm{Reg}_0)$ pouvait prendre pour partenaire
  d'un terme ajouté un nœud qui dépend de la somme : le terme faisait un
  cycle, et le calcul des hauteurs ne terminait pas (`brass.dsp` et
  `brassMIDI.dsp`, à partir de $β = 0{,}25$). Elle prenait aussi pour modèle
  un terme qui contenait un élément neutre ajouté par $(\mathrm{Reg}_e)$, et
  le critère échouait (`brass.dsp`). Les deux premières gardes de la section
  « Mise en œuvre » corrigent ces erreurs ;
- dans les outils des tests plantés, l'export écrivait l'élément neutre
  d'un produit relevé comme 0, et l'évaluateur rejetait $\mathrm{pow}(x, 2)$
  pour $x < 0$ : les sorties de 5 programmes ne concordaient pas, et
  concordent toutes depuis.

## Corrections proposées pour l'algorithme

1. **Phase 2.** Ne découper que les classes qui contiennent une chaîne, et
   ne découper toute une composante que si elle n'en contient aucune
   (variante `chains`).
2. **Ordre.** Ranger les créneaux d'un groupe fusionné dans l'ordre de ses
   projections (variante `slots`).
3. **Profondeur.** Garder $d = 1$ par défaut. Les tests plantés montrent
   que $d = 0$ réunit des classes que la structure plantée distingue, et
   que l'avantage de $d = 0$ sur les programmes irréguliers disparaît avec
   le joker et la descente.
4. **Régularisation.** Remplacer la régularisation de la version 2 par la
   politique `full,j,d` : toutes les collections (opérandes des classes de
   nœuds ⊕{}, positions des classes de primitives, sorties, définitions des
   groupes), $(\mathrm{Reg}_e)$ et $(\mathrm{Reg}_@)$, le joker, la
   descente, la règle de terminaison, et une nouvelle unification après
   chaque tour de relèvements. Sur les tests plantés, à $d = 1$, les classes
   absentes passent de 3,0 % à 0,4 % et les classes coupées de 2,7 % à
   0,3 % ; sur le corpus réel, le critère reste vrai, le code est inchangé,
   le nombre de classes baisse de 1,4 %, et la part des rassemblements
   parfaits de 80,9 % à 80,1 %.

5. **Remplissage par des zéros.** Ajouter $(\mathrm{Reg}_0)$ dans les
   classes de sommes, avec un budget $β = 0{,}25$. Sur les tests plantés, les
   réductions des produits matrice-vecteur creux deviennent uniformes (212
   sur 215, contre 15), et les classes absentes de la famille irr-zero sont
   toutes retrouvées ; sur le corpus réel, la règle est rare (38 zéros dans
   4 programmes) et ne dégrade rien. Un budget de 0,5 l'applique dans 39
   programmes, au prix de 196 duplications et de 282 produits calculés pour
   rien. La forme dans une collection n'a pas montré d'effet propre.

Ces points sont à reporter dans la description de l'algorithme. Reste à
comparer l'ordre à l'optimum calculé exhaustivement.

# Conclusion

**La question.** La version 2 décrit un algorithme qui regroupe en vecteurs
les signaux d'un programme Faust qui font le même calcul. La version 3 a
vérifié, sur le compilateur réel, que cet algorithme est correct, qu'il
trouve les vecteurs qu'on attend, et qu'il reste rapide.

**Ce qui est établi.**

- **L'algorithme est correct.** Dans plus de 113 000 vectorisations (245
  programmes réels sous 18 réglages, bancs de filtres, programmes
  synthétiques, 2 600 programmes plantés sous 21 réglages), le critère de
  correction est vrai : le programme vectoriel, remis à plat, redonne
  exactement le programme d'origine. Le code produit par le compilateur
  n'est pas modifié.
- **Il retrouve la structure attendue.** Un banc `par(i, n, …)` donne un
  vecteur de largeur $n$ par rôle, jusqu'à $n = 256$ ; au-delà, des
  coefficients égaux, partagés par le compilateur, réunissent deux de ces
  vecteurs. Dans les programmes plantés,
  dont on connaît d'avance les vecteurs, ceux des programmes réguliers sont
  tous retrouvés.
- **Il est rapide.** Le temps croît à peu près comme la taille du programme :
  au plus 2,4 µs par nœud ou arc, et au plus 35 ms pour le plus grand
  programme du corpus.
- **Il est déterministe.** Deux exécutions, ou deux écritures d'un même
  programme, donnent le même résultat.

**Ce qui a dû être corrigé ou ajouté.** Les mesures ont montré quatre
faiblesses de la version 2, chacune corrigée et mesurée, et la règle des
zéros, que la version 2 laissait en option, a été réalisée :

1. **Les voies irrégulières.** Quand une voie d'un vecteur est simplifiée
   par le compilateur (un gain qui vaut 1, un retard nul, un opérande
   absent), la version 2 ne retrouve pas ce vecteur et coupe souvent ceux
   qui en dépendent. La régularisation
   généralisée (`full,j,d`) remet la voie dans la forme des autres : sur les
   programmes plantés, la part des vecteurs perdus passe de 3,0 % à 0,4 %.
2. **Les découpages inutiles.** La phase 2 coupait des vecteurs qui
   n'avaient pas besoin de l'être ; il suffit de couper ceux qui contiennent
   une chaîne (`chains`).
3. **L'ordre des voies.** L'ordre de la version 2 range mal les groupes
   récursifs fusionnés, ce qui ajoute des permutations ; l'ordre `slots` le
   corrige (programmes où l'heuristique fait pire que l'ordre planté : de 125
   à 22 sur 2 200).
4. **La profondeur.** Le réglage $d = 1$ est le bon compromis : plus petit,
   il réunit des calculs qui devraient rester séparés ; plus grand, il en
   sépare qui devraient être réunis.
5. **Les termes nuls.** Quand un coefficient vaut 0 sur une voie, par
   exemple dans une matrice creuse, le compilateur efface le terme, et la
   somme de cette voie n'a plus la forme des autres. $(\mathrm{Reg}_0)$
   remet un terme $0 · x$ à sa place, dans la limite de 25 % de zéros : les
   produits par des matrices creuses plantées redeviennent une seule
   opération de même forme sur toutes les voies. Dans les programmes
   réels, le cas est rare ; un budget plus large y ajoute surtout des
   calculs inutiles.

**Ce qui reste ouvert.**

- Le budget de zéros est fixé par les mesures, et non par un modèle de
  coût : le choix entre un zéro calculé pour rien et une réduction non
  uniforme dépend de la génération de code.
- L'ordre n'est pas comparé à l'ordre optimal ; on sait seulement qu'il fait
  rarement pire que l'ordre planté.
- La terminaison est démontrée pour la régularisation généralisée, mais la
  borne par la hauteur du programme, annoncée par $(H_4)$, ne l'est pas.
- Les classes trouvées n'ont pas été inspectées à la main pour confirmer
  $(H_9)$, et la comparaison avec l'option `-fam` $(M_8)$ n'est pas faite.

**Génération de code.** Le complément `generation-code-v3.md` écrit du code
C++ à partir de $V_{\mathrm{N}}$ et le compare aux modes `-scal` et `-vec` de
Faust. Le code est juste sur tout ce qui est émis. Sur les bancs de
récursions parallèles d'au moins 64 voies, il est de 1,2 à 4,9 fois plus
rapide que le meilleur mode de Faust, mais il ne l'est pas en général :
sur le corpus, il est en moyenne aussi rapide que `-vec`. L'hypothèse
$(H_{10})$, selon laquelle le gain croît avec la largeur, est réfutée. Un
mode mixte, qui calcule les cycles selon les voies et choisit la disposition
du reste par une coupe minimale, fait presque aussi bien que le meilleur
parcours choisi après coup, sans changer cette réponse. L'hypothèse
$(H_{10}')$, qui fondait le gain sur des cycles larges et réguliers, est
réfutée à son tour.

**La suite.** Les corrections ci-dessus sont à reporter dans la description
de l'algorithme. La version 4 étendra le langage (on-demand, horloges,
éléments d'interface, tables), sur la base d'un algorithme désormais validé
par l'expérience.

# Index des notations nouvelles

Les notations de la version 2 sont rappelées dans la section « Rappel des
notations ». Celles qu'introduit la présente note sont les suivantes.

| notation | signification | définie dans |
| :--- | :--- | :--- |
| $\mathsf{clé}(s)$, $\mathsf{ty}(s)$ | clé d'un nœud, nature entière ou réelle | La clé d'un nœud |
| feuille à données, primitive, opaque | statuts des constructeurs réels | Correspondance des constructeurs |
| $(M_1)$ à $(M_8)$, $ρ$ | mesures, taux de compression | Mesures |
| $(H_1)$ à $(H_9)$ | hypothèses à tester | Hypothèses à tester |
| créneau | position d'une définition dans un groupe fusionné | Mise en œuvre, Ordre |
| rassemblement parfait, duplication, mélange, permutation ou sélection | catégories de rassemblements | Mise en œuvre, Rassemblements |
| classe qui contient une chaîne | un membre est descendant strict d'un autre | Mise en œuvre, Phase 2 |
| politiques `full`, joker, descente | régularisation généralisée | Mise en œuvre, Régularisation |
| profil, terme modèle, partenaires, budget $β$ | remplissage par des zéros, $(\mathrm{Reg}_0)$ | Mise en œuvre, Régularisation |
| réduction uniforme | réduction dont toutes les voies ont la même forme | Campagne 3 |
| classe plantée, ordre planté | nœud du programme vectoriel tiré au hasard, ordre de ses voies | Tests à structure plantée |
| classe exacte, incluse, coupée, absente, retrouvée | statuts d'une classe plantée | Tests à structure plantée |
