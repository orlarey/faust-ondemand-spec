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
- Une section « Résultats », vide à ce stade, que les campagnes rempliront.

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

Un échec du critère arrête la campagne : c'est une erreur, de l'algorithme ou
du prototype, et non une mesure.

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
| `-vsig-dump` | écrit $V_{\mathrm{N}}$ sous forme textuelle |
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
racines (sorties, définitions des groupes) pendant l'unification ; la
politique `ac,e,ops` l'applique en plus, avant l'unification, aux opérandes
des nœuds ⊕{}. $(\mathrm{Reg}_@)$ et $(\mathrm{Reg}_0)$ ne sont pas réalisées.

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
pas réalisée.

# Résultats

Cette section sera remplie au fil des campagnes. Pour chacune : la date, la
version du compilateur, les paramètres, les mesures agrégées, et le verdict
sur les hypothèses concernées.

# Index des notations nouvelles

Les notations de la version 2 sont rappelées dans la section « Rappel des
notations ». Celles qu'introduit la présente note sont les suivantes.

| notation | signification | définie dans |
| :--- | :--- | :--- |
| $\mathsf{clé}(s)$, $\mathsf{ty}(s)$ | clé d'un nœud, nature entière ou réelle | La clé d'un nœud |
| feuille à données, primitive, opaque | statuts des constructeurs réels | Correspondance des constructeurs |
| $(M_1)$ à $(M_8)$, $ρ$ | mesures, taux de compression | Mesures |
| $(H_1)$ à $(H_9)$ | hypothèses à tester | Hypothèses à tester |
