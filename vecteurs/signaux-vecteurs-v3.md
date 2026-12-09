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

**Corrections de l'algorithme proposées par les mesures**

- En phase 2, ne découper que les classes dont un membre dépend d'un autre
  membre : la règle de la version 2 découpe aussi des classes qui n'en ont
  pas besoin.
- En phase 3, ranger les définitions d'un groupe fusionné dans l'ordre de
  ses projections.
- Appliquer la régularisation aussi aux opérandes des classes de nœuds ⊕{},
  en refaisant l'unification après chaque relèvement.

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
| `-vsig-reg <politique>` | `none`, `ac,e` (par défaut) ou `ac,e,ops` : voir « Régularisation » ci-dessous |
| `-vsig-order <ordre>` | `down` (l'ordre descendant de la version 2, par défaut) ou `slots` : voir « Ordre » ci-dessous |
| `-vsig-split <mode>` | `all` (la phase 2 de la version 2, par défaut) ou `chains` : voir « Phase 2 » ci-dessous |
| `-vsig-dump` | écrit $V_{\mathrm{N}}$ sous forme textuelle, précédée de la liste des classes découpées en phase 2 |
| `-vsig-tsv <fichier>` | ajoute au fichier une ligne de mesures |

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

Seules $(\mathrm{Reg}_{\mathrm{AC}})$ et $(\mathrm{Reg}_e)$ sont réalisées.
Un membre isolé d'une collection, c'est-à-dire seul de sa signature, est
relevé en $⊕\{e_⊕, u\}$ quand la signature de ce relèvement est la signature
majoritaire de la collection. La politique `ac,e` l'applique aux collections
racines (sorties, définitions des groupes) pendant l'unification. La
politique `ac,e,ops` l'applique en plus à deux sortes de collections
d'opérandes :

- avant l'unification, aux opérandes de chaque nœud ⊕{} ;
- après l'unification, aux opérandes de chaque classe de nœuds ⊕{},
  c'est-à-dire à tous les opérandes de tous ses membres. Un relèvement
  change alors les opérandes d'un nœud déjà classé : l'unification est
  refaite entièrement, et l'on recommence jusqu'à ce qu'aucun relèvement ne
  s'applique.

$(\mathrm{Reg}_@)$ et $(\mathrm{Reg}_0)$ ne sont pas réalisées.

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
- une voie d'un nœud ⊕{} donne le multi-ensemble de ses opérandes, lus à
  travers la réduction ; privé des éléments neutres ajoutés par
  $(\mathrm{Reg}_e)$, il doit être égal au multi-ensemble des opérandes du
  nœud de $S_{\mathrm{N}}$ : c'est la normalisation restreinte à ce que la
  régularisation ajoute et à l'ordre des opérandes ;
- une voie d'une projection, lue dans un groupe fusionné, doit désigner la
  même projection de $S_{\mathrm{N}}$ : c'est le renommage $X ↦ X^{\flat}$,
  défait ;
- les sorties et les définitions des groupes, lues à travers leurs
  rassemblements, doivent être celles de $S_{\mathrm{N}}$.

Le vérificateur a été mis en défaut volontairement : une variable
d'environnement, `FAUST_VSIG_FAULT`, permute deux entrées d'une réindexation,
et le critère échoue alors (trois programmes synthétiques sur quatre ; le
quatrième permute deux opérandes d'une même somme, ce qui ne change pas la
sémantique).

## Mesures non réalisées

La mesure $(M_8)$, la comparaison avec les familles de l'option `-fam`, n'est
pas réalisée. L'écriture textuelle de $V_{\mathrm{N}}$ désigne les nœuds
opaques par leur clé, sans les imprimer : `ppsig` déplie le DAG sans partage,
et son temps est exponentiel sur certains programmes.

# Résultats

## Conditions communes

Toutes les campagnes ont été exécutées le 9 décembre 2026, avec le même
binaire : dépôt `orlarey/faust-vectoriel`, branche `ccr-2142cacb-x7mc69`,
`Source commit: ddfd6b6ea`. La commande est `tests/vectorize/run-all.sh` ;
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
  banc `bank-4.dsp`.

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

$(\mathrm{Reg}_@)$ et $(\mathrm{Reg}_0)$ ne sont pas réalisées : cette partie
du plan reste à faire.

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

## Bilan des hypothèses

| hypothèse | verdict | appui |
| :--- | :--- | :--- |
| $(H_1)$ validité | confirmée sur le corpus | critère vrai dans les 9 campagnes sur le corpus réel (2 196 vectorisations), pour les 7 bancs sous deux politiques et pour les 13 programmes synthétiques |
| $(H_2)$ régularité | confirmée | bancs : une classe de largeur $n$ par rôle jusqu'à $n = 256$, puis deux classes de coefficients réunies par le partage des constantes ; programmes réels : jusqu'à 544 (`fdnRev.dsp`) |
| $(H_3)$ profondeur | confirmée dans sa forme, à nuancer | compromis monotone, sans valeur dominante ; $d = 1$ est la plus grande profondeur qui laisse un regroupement à plus de la moitié des programmes |
| $(H_4)$ terminaison | confirmée empiriquement | au plus 2 tours (à $d = 0$, et avec `ops` sur le banc de taille 1 024) ; le plafond de 1 000 n'est jamais atteint ; la preuve reste à écrire |
| $(H_5)$ chaînes | réfutée en partie | 40 découpages sur 137 hors chaînes, pour une perte faible (63 classes sur 28 376) ; la variante `chains` les supprime sauf un |
| $(H_6)$ ordre | non testée | la comparaison exhaustive n'est pas faite ; l'ordre `slots` corrige le seul défaut observé |
| $(H_7)$ canonicité | confirmée sur l'échantillon | 244 programmes deux fois, deux paires |
| $(H_8)$ complexité | confirmée | temps par nœud ou arc borné (au plus 2,4 µs), de $n = 16$ à $n = 1\,024$ et sur le corpus réel |
| $(H_9)$ clé | non réfutée | $M_1$ partout vrai ; l'inspection des classes reste à faire |

## Corrections du prototype

Deux erreurs du prototype, et non de l'algorithme, ont été trouvées pendant
les campagnes et corrigées avant les mesures rapportées ici :

- `-vsig-reg none` activait la régularisation, parce que l'option était
  analysée en cherchant la lettre `e` ; les valeurs des options sont
  désormais vérifiées exactement ;
- l'écriture textuelle de $V_{\mathrm{N}}$ imprimait les nœuds opaques avec
  `ppsig`, qui déplie le DAG sans partage ; 16 programmes dépassaient le
  délai de 120 s du compilateur. Les nœuds opaques sont maintenant désignés
  par leur clé.

## Corrections proposées pour l'algorithme

1. **Phase 2.** Ne découper que les classes qui contiennent une chaîne, et
   ne découper toute une composante que si elle n'en contient aucune
   (variante `chains`).
2. **Ordre.** Ranger les créneaux d'un groupe fusionné dans l'ordre de ses
   projections (variante `slots`).
3. **Profondeur.** Garder $d = 1$ par défaut.
4. **Régularisation.** Appliquer $(\mathrm{Reg}_{\mathrm{AC}})$ et
   $(\mathrm{Reg}_e)$ aussi aux collections d'opérandes des classes de
   nœuds ⊕{}, en refaisant l'unification après chaque relèvement. La version 2
   ne le prévoit pas ; le banc de taille 1 024 montre qu'il le faut pour
   retrouver une opération voie par voie, même si le corpus réel n'en offre
   aucun cas.

Ces points sont à reporter dans la description de l'algorithme. La
politique de régularisation par défaut reste à trancher avec
$(\mathrm{Reg}_@)$ et $(\mathrm{Reg}_0)$.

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
