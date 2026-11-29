# L'interpréteur de référence

`clocked.py` applique à la lettre les équations de `clocks.md` et de `clocked-signals.md`. C'est un juge, indépendant du compilateur : il ne compile rien, n'optimise rien, et trouve chaque valeur en dépliant son équation.

```
python3 test_documents.py        # ou : make test, à la racine du dépôt
```

Il ne demande que Python 3, sans aucune dépendance.

## Ce qu'il contient

| Partie | Ce qu'elle transcrit |
| :--- | :--- |
| les horloges | `derive(p, r)` avec la loi p · 1 = p, `parent`, `cadence`, les ancêtres, l'ordre, la plus profonde |
| les règles d'horloge | `clock(s)` : le jugement ⊢ s : c, avec les règles (op), (mem), (up), (hyp) et (proj) ; `check_clock(c)` : ⊢ c ok |
| la sémantique | `Run.at(s, c, n)` : le crochet ⟦s⟧ indicé par c, à l'instant n ; `Run.fait` et `Run.pi` : fait(t) et la remontée π(n) |
| la propagation | `Propagation` : ⟦C⟧ indicé par k, avec la règle de la région, celle de la table et celle de l'entrelacement |
| un programme | `Program(process)` : `process` propagé sous l'horloge des échantillons, puis exécuté |

Les circuits s'écrivent avec des constructeurs Python : `seq`, `par`, `split`, `merge`, `rec`, `ondemand`, `upsampling`, `downsampling`, `framed`, `rdtable`, `rwtable`. Par exemple, `ondemand(+(1) ~ _)` :

```python
ramp = rec(apply(prim("+"), num(1)), WIRE)
Program(ondemand(ramp)).run(6, inputs=[[1, 0, 0, 1, 1, 0]])    # [[1, 1, 1, 2, 3, 3]]
```

## Ce que les tests rejouent

`test_documents.py` rejoue les tableaux, les lois et les exemples des deux documents ; chaque test nomme la section qu'il rejoue.

- **`clocks.md`** : la cadence neutre, l'horloge racine, les deux tableaux de la remontée, les étapes du programme, l'arbre des ancêtres, la cadence nulle.
- **`clocked-signals.md`** : les vues et la sortie, le slider retardé, `1@2` dans les trois régions, les tables, l'entrelacement et son équivalence avec `Delay` et `Up`, les règles d'horloge, les lois, les exemples.
- **Les zones de calcul** : le rang d'un signal dans une horloge (`rank`), sa zone (`zone`), le détour par un filtre du parent et le code à deux blocs qu'il impose, les situations qui n'en sont pas, la sortie relue depuis sa propre horloge (`unexit`) : le signal lui-même pour une sélection, la valeur du dernier sous-instant pour une subdivision ; un signal lu par deux boucles d'une même subdivision, dont la sémantique donne les valeurs.
- **Les enrobages de `tests/impulse-tests/Make.od`** du prototype (`twin`, `one`, `half`, `down`, `up`, `updown`), sur un petit programme : la réponse attendue par chaque mode y est déduite des équations.

## Ce qui appartient à l'interpréteur, et non aux documents

- **Les groupes récursifs sont nommés** : un symbole par groupe. La propagation est mémorisée, si bien que le même circuit propagé deux fois, avec les mêmes entrées et sous la même horloge, donne les mêmes signaux. Cela tient lieu de l'identité d'arbre du compilateur.
- **La demande d'un `ondemand` est lue telle quelle** : l'interpréteur n'a pas de types, et ne fait pas la conversion en entier que la règle de la région ajoute à une demande flottante. Ses demandes sont des entiers.
- **Un index hors de sa table est refusé**, et non saturé : un juge signale l'obligation qui échoue.
