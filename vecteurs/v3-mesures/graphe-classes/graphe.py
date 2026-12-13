#!/usr/bin/env python3
"""Builds a self-contained HTML page that draws the signal graph of the vector normal form,
one colour per vector class, for several examples and several vectorizer settings.

Usage : python3 graphe.py <exports dir> <out.html>

Input, for each example E and setting S : <exports>/E-S.txt, written by faust -vsig-export :
    n <id> <kind> <key> <acop> <class> <lifted> <value|input|group/index|-> : <children>
    g <group> : <defs>
    o : <outputs>
and <exports>/measures.tsv (one -vsig-tsv line per run) and <exports>/compiler.txt ; and, for
the fusion budgets B of the tile emitter, <exports>/E-S-bB.loops, written by -vsig-cpp-loops :
    a <array> <class> <rate> <where> <why> <loops> : <member nodes>
    r <array> : <reader arrays, -1 for an output>
The bipartitions of the per-sample graph come from ../coupures/coupe.py, on the budget-0 loops.

Regularization only appends nodes (lifted = 1) and rewires their consumers, so the node ids of
an example are the same in every setting.  The layout is computed once per example, on the
graph of the setting that has the most nodes, and shared by all settings.
"""
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupures"))
import coupe  # noqa: E402
import rum  # noqa: E402

# the bipartitions shown : (key, classes kept whole, least balance)
CUTS = [("n25", False, 0.25), ("n40", False, 0.40), ("c25", True, 0.25)]


def cuts_of(graph, loops, ids):
    out = {}
    for key, by_class, least in CUTS:
        G = coupe.Graph(graph, loops, 128, by_class)
        if sum(G.cw) == 0:
            continue
        s = coupe.summary(G, 128)
        r = coupe.best(s["recs"], least)
        if r is None:
            out[key] = dict(none=True, comps=G.m, W=s["W"], bigcomp=round(s["bigcomp"], 3))
            continue
        loop, buf = coupe.loops_of(G, r, ids)
        out[key] = dict(loop=loop, buf=buf, balance=round(r["balance"], 3), w1=r["w1"], W=s["W"],
                        buffers=r["buffers"], values=s["values"], comps=G.m, cands=s["cands"],
                        front=[[round(f["balance"], 3), f["buffers"]] for f in s["front"]])
    return out

EXAMPLES = [
    ("banc", "Banc de quatre résonateurs",
     "process = _ <: par(i, 4, fi.pole(0.9 - 0.1*i) * (i+1)) :> _;",
     "Les opérandes de la somme forment une collection : les trois produits × se regroupent, puis, "
     "par congruence, leurs opérandes (trois IIR, trois gains). La bande 1 a le gain 1 : elle n’a pas "
     "de produit, son IIR reste seul. La régularisation insère le produit virtuel 1 × IIR et les quatre "
     "IIR se rejoignent. Ici d n’a pas d’effet : × et IIR diffèrent déjà par leur tête."),
    ("cascades", "Cascades de un, deux et trois pôles",
     "process = _ <: par(i, 3, seq(j, i+1, fi.pole(0.5 + 0.1*i)));",
     "Les trois sorties forment la collection de départ. À d = 0 elles se regroupent toutes, puis la "
     "position 0 est mélangée (in0 pour la première, un IIR pour les deux autres). À d = 1 la signature "
     "voit la tête des enfants : IIR(in, c) se sépare de IIR(IIR, c). À d = 2 les signatures des sorties "
     "diffèrent toutes : plus aucun regroupement."),
    ("dbmeter", "dbmeter (examples/analysis)", None, None),
    ("DNN", "DNN (examples/filtering)", None, None),
    ("phaser", "phaser (examples/phasing)", None,
     "Grand graphe : faites défiler pour zoomer, glissez pour vous déplacer ; les constantes sont "
     "masquées par défaut."),
]
SETTINGS = [
    ("d0", "d = 0", "0", "none"),
    ("d1", "d = 1", "1", "none"),
    ("d1reg", "d = 1, régularisation", "1", "full,j,d"),
    ("d2", "d = 2", "2", "none"),
    ("dinf", "d = ∞", "inf", "none"),
]

BINOPS = ["+", "-", "×", "/", "%", "<<", ">>", ">>>", ">", "<", "≥", "≤", "==", "≠", "&", "|", "^"]
PRIMS = {
    "SigIIR/2": "IIR", "SigFIR/2": "FIR", "SigDelay/2": "@", "SigNeg/1": "−x",
    "SigFloatCast/1": "float", "SigIntCast/1": "int", "SigSelect2/3": "select2",
    "SigAttach/2": "attach", "SigVBargraph/1": "vbargraph", "SigHBargraph/1": "hbargraph",
    "SigFrac/1": "frac", "SigCfrac/1": "1−frac", "SigPrefix/2": "prefix",
}


def label(key, kind, value, acop):
    k = key.split("#")[0]
    if kind == "In":
        return "in" + value
    if kind == "Proj":
        g, i = value.split("/")
        return "X%s.%s" % (g, i)
    if k == "Const":
        v = float(value)
        return ("%d" % v) if v == int(v) and abs(v) < 1e9 else ("%.4g" % v)
    if k.startswith("Leaf/Sig"):
        return k[len("Leaf/Sig"):].lower()
    if k == "AC+":
        return "+"
    if k == "ACx":
        return "×"
    if k.startswith("BinOp/"):
        b = int(k.split("/")[1])
        return BINOPS[b] if b < len(BINOPS) else k
    if k.startswith("X/"):
        return k.split("/")[1]
    return PRIMS.get(k, k.replace("Sig", "").split("/")[0])


def parse(path):
    nodes, groups, outputs = {}, {}, []
    with open(path) as f:
        for line in f:
            head, _, tail = line.partition(":")
            w = head.split()
            if not w:
                continue
            ch = [int(x) for x in tail.split()]
            if w[0] == "n":
                nodes[int(w[1])] = dict(kind=w[2], key=w[3], acop=int(w[4]), cls=int(w[5]),
                                        lifted=w[6] == "1", value=w[7], ch=ch)
            elif w[0] == "g":
                groups[int(w[1])] = ch
            elif w[0] == "o":
                outputs = ch
    return nodes, groups, outputs


def layout(nodes, outputs):
    """Layered layout, data flowing left to right.  Operators sit at their height; inputs at
    layer 0; constants, user interface leaves and projections one layer left of their first
    consumer.  Order inside a layer : barycentre sweeps."""
    ids = sorted(nodes)
    parents = defaultdict(list)
    for n in ids:
        for c in nodes[n]["ch"]:
            parents[c].append(n)
    height = {}

    def h(n):
        if n not in height:
            height[n] = 0  # guard; the graph is acyclic (recursion goes through Proj)
            height[n] = 0 if not nodes[n]["ch"] else 1 + max(h(c) for c in nodes[n]["ch"])
        return height[n]

    sys.setrecursionlimit(100000)
    for n in ids:
        h(n)
    layer = {}
    for n in ids:
        if nodes[n]["kind"] == "In":
            layer[n] = 0
        elif not nodes[n]["ch"] and parents[n]:
            layer[n] = None
        else:
            layer[n] = height[n] + 1
    for n in ids:
        if layer[n] is None:
            layer[n] = max(1, min(height[p] + 1 for p in parents[n]) - 1)
    # first order : depth-first from the outputs, children in order
    seen, order = set(), []

    def dfs(n):
        if n in seen:
            return
        seen.add(n)
        for c in nodes[n]["ch"]:
            dfs(c)
        order.append(n)

    for o in outputs:
        dfs(o)
    for n in ids:
        dfs(n)
    # long edges get one dummy per crossed layer, so that they keep a lane of their own
    rank = {n: i for i, n in enumerate(order)}
    layers = defaultdict(list)
    for n in order:
        layers[layer[n]].append(n)
    nb = defaultdict(list)
    dummies = {}
    leaf = lambda n: not nodes[n]["ch"]
    span = lambda c, p: layer[p] - layer[c] - 1
    edges = {(c, p) for p in ids for c in nodes[p]["ch"]}
    # in large graphs the edges leaving shared leaves (inputs, constants, controls) would
    # need thousands of dummies : they are then drawn directly
    total = sum(span(c, p) for c, p in edges)
    routed = edges if total <= 2 * len(ids) else {(c, p) for c, p in edges if not leaf(c)}
    if sum(span(c, p) for c, p in routed) > 2 * len(ids):
        routed = set()
    for p in ids:
        for c in nodes[p]["ch"]:
            if (c, p) in dummies:
                continue
            if (c, p) not in routed:
                nb[c].append(p)
                nb[p].append(c)
                dummies[(c, p)] = []
                continue
            prev, chain = c, []
            for L in range(layer[c] + 1, layer[p]):
                d = ("d", c, p, L)
                rank[d] = rank[c] + 0.5
                layers[L].append(d)
                chain.append(d)
                nb[prev].append(d)
                nb[d].append(prev)
                prev = d
            nb[prev].append(p)
            nb[p].append(prev)
            dummies[(c, p)] = chain
    pos = {}
    for L in layers.values():
        for i, n in enumerate(L):
            pos[n] = i - (len(L) - 1) / 2.0
    for sweep in range(16):
        keys = sorted(layers) if sweep % 2 == 0 else sorted(layers, reverse=True)
        for k in keys:
            L = layers[k]

            def bary(n):
                v = [pos[m] for m in nb[n]]
                return (sum(v) / len(v) if v else pos[n], rank[n])

            L.sort(key=bary)
            for i, n in enumerate(L):
                pos[n] = i - (len(L) - 1) / 2.0
    routes = {"%d-%d" % cp: [[d[3], round(pos[d], 2)] for d in ch] for cp, ch in dummies.items() if ch}
    return {n: (layer[n], pos[n]) for n in ids}, routes


def mixed_positions(nodes):
    """For each class of operators of fixed arity, the argument positions whose children lie in
    several classes (a gather) : {class : [p, ...]}."""
    members = defaultdict(list)
    for n, v in nodes.items():
        if v["kind"] == "Prim":
            members[v["cls"]].append(n)
    mixed = {}
    for c, ms in members.items():
        if len(ms) < 2:
            continue
        ar = len(nodes[ms[0]]["ch"])
        ps = [p for p in range(ar) if len({nodes[m]["ch"][p] for m in ms if p < len(nodes[m]["ch"])}) > 1
              and len({nodes[nodes[m]["ch"][p]]["cls"] for m in ms if p < len(nodes[m]["ch"])}) > 1]
        if ps:
            mixed[c] = ps
    return mixed


BUDGETS = ["0", "8"]


def parse_loops(path, groups, nodes):
    """The arrays of the emitted code : for each node, its array ; for each array, where it is
    computed, why it is stored, the loops that compute it and its readers.  A projection X_g.i
    belongs to the array of the definition i of the group g."""
    arr, info = {}, {}
    with open(path) as f:
        for line in f:
            head, _, tail = line.partition(":")
            w = head.split()
            if not w or w[0] == "#":
                continue
            if w[0] == "a":
                a = int(w[1])
                info[a] = dict(cls=int(w[2]), rate=int(w[3]), where=w[4], why=w[5],
                               loops=[] if w[6] == "-" else w[6].split(","), readers=[])
                for m in tail.split():
                    arr[int(m)] = a
            elif w[0] == "r":
                info[int(w[1])]["readers"] = [int(x) for x in tail.split()]
    for n, v in nodes.items():
        if v["kind"] == "Proj" and n not in arr:
            g, i = (int(x) for x in v["value"].split("/"))
            d = groups.get(g, [])
            if i < len(d) and d[i] in arr:
                arr[n] = arr[d[i]]
    return dict(arr=arr, info=info)


def measures(path):
    rows = {}
    with open(path) as f:
        hdr = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(hdr, line.rstrip("\n").split("\t")))
            name = os.path.basename(r["prog"])[:-4]
            rows[(name, r["d"], "none" if r["reg"] in ("none", "-", "") else r["reg"])] = r
    return rows


def main():
    src, out = sys.argv[1], sys.argv[2]
    meas = measures(os.path.join(src, "measures.tsv"))
    with open(os.path.join(src, "compiler.txt")) as f:
        compiler = f.read().strip()
    data = []
    for name, title, code, note in EXAMPLES:
        graphs = {tag: parse(os.path.join(src, "%s-%s.txt" % (name, tag))) for tag, *_ in SETTINGS}
        big = max(graphs.values(), key=lambda g: len(g[0]))
        pos, routes = layout(big[0], big[2])
        base = big[0]
        ex = dict(name=name, title=title, code=code, note=note, nodes=[], settings=[], routes=routes)
        for n in sorted(base):
            v = base[n]
            x, y = pos[n]
            ex["nodes"].append([n, label(v["key"], v["kind"], v["value"], v["acop"]), v["kind"], x, round(y, 2)])
        for tag, lab, d, reg in SETTINGS:
            nodes, groups, outputs = graphs[tag]
            mixed = mixed_positions(nodes)
            size = defaultdict(int)
            for v in nodes.values():
                size[v["cls"]] += 1
            m = meas.get((name, d, "none" if reg == "none" else reg))
            if m is None:
                m = next((r for (a, b, c), r in meas.items() if a == name and b == d and c != "none"), {})
            ex["settings"].append(dict(
                tag=tag, label=lab,
                present=sorted(nodes),
                cls={n: v["cls"] for n, v in nodes.items()},
                lifted=[n for n, v in nodes.items() if v["lifted"]],
                ch={n: v["ch"] for n, v in nodes.items()},
                groups={g: ds for g, ds in groups.items()},
                outputs=outputs,
                mixed=mixed,
                loops={b: parse_loops(os.path.join(src, "%s-%s-b%s.loops" % (name, tag, b)), groups, nodes)
                       for b in BUDGETS},
                rum={b: rum.Program(os.path.join(src, "%s-%s.txt" % (name, tag)),
                                    os.path.join(src, "%s-%s-b%s.loops" % (name, tag, b))).loops()
                     for b in BUDGETS},
                cuts=cuts_of(os.path.join(src, "%s-%s.txt" % (name, tag)),
                             os.path.join(src, "%s-%s-b0.loops" % (name, tag)), sorted(nodes)),
                stats=dict(nodes=len(nodes), classes=len(size),
                           wide=sum(1 for s in size.values() if s > 1),
                           lscal=m.get("lscal"), lvec=m.get("lvec"), compress=m.get("compress"),
                           gathers=m.get("gathers"), perfect=m.get("perfect"),
                           wmean=m.get("wmean"), wmax=m.get("wmax"))))
        data.append(ex)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "page.html")) as f:
        page = f.read()
    blob = json.dumps(dict(compiler=compiler, examples=data, machine=rum.MACHINE), separators=(",", ":"))
    page = page.replace("/*DATA*/null", blob.replace("</", "<\\/"))
    with open(out, "w") as f:
        f.write(page)


if __name__ == "__main__":
    main()
