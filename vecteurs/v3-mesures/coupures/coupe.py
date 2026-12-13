#!/usr/bin/env python3
r"""coupe.py : two per-sample loops cut out of the signal graph of V_N, by minimum cuts.

usage : coupe.py <graph.txt> <loops | -> [-T 128] [--classes]      one program : its front
        coupe.py --corpus <dir> <out.tsv> [-T 128] [--classes]      every <name>.txt of <dir>,
                                                                     with <name>-b0.loops if any

The graph is the export of -vsig-export (d = 1, no regularization) ; the loops file
(-vsig-cpp-loops, budget 0) gives the rate of every node. Another compiler can write the graph
alone, in the same format, and pass - for the loops file :
    n <id> <kind> <key> <acop> <class> <lifted> <value> : <children>
        kind : Leaf (constant or control), In (input), Proj (value of a recursive group), AC (n-ary
        sum or product), Prim (any other operation) ; key : the operation, a head and an arity
        separated by /, then #<type> (SigDelay/2#1, BinOp/3#1, X/sin/1#1, SigIIR/3#1, ACx#1,
        Const#1...) ; acop and lifted are not read ; class : the vector class, read with --classes
        only (give each node its own otherwise) ; value : the number of a constant Leaf, g/i for
        a Proj, - otherwise ; a SigDelay has two children, the delayed signal and the delay
    g <group> : <the definitions of the recursive group, in order>
    v <rate> : <ids>      0 constant, 1 once per block, 2 every sample (2 if absent)
    m <id> <least>        a lower bound of the delay of the SigDelay <id> when it is not a constant
Without an m line, a delay that is not a constant counts as shorter than T. The per-sample graph keeps the nodes
computed at every sample : constants, controls and what is computed once per block are left
out, and so are the inputs (every loop reads them for free). A projection is its definition.

Two loops run one after the other over a tile of T samples ; the second reads what the first
computed, through a buffer of T values. Hence :
- order : a node of the first loop has all its predecessors in the first loop (the first loop
  is closed upstream) ;
- recursion : a cycle stays in one loop, unless it goes through a delay of at least T (the
  value then comes from the previous tile) ; the graph is reduced to its strongly connected
  components, the edges through a constant delay of at least T being left out ;
- the price of a cut : one buffer per value computed in the first loop and read in the second.

With --classes, the members of a vector class of V_N stay in one loop : the class is merged
into one component before the reduction.

The weight of a node is an estimate of its operations : n - 1 for an n-ary sum or product,
4 for a division or a remainder, 8 for a function of the C library, 2n - 3 for a filter
(SigFIR, SigIIR) of n operands, 0 for a bargraph or an attach, 1 otherwise.

A bipartition is a minimum cut (max-flow, scipy) of the graph of Picard's closure problem, with
the buffer price written as x_u - prod_{v in succ(u)} x_v (one auxiliary vertex per value),
between two seeds : the components before beta - delta and after beta + delta of a weighted
topological order (ASAP levels, then ALAP levels), for beta in 0.05 .. 0.95 and delta in
0, 0.05, 0.1, 0.2, 0.3. delta = 0 is the cut along the order itself, with no freedom. The
front keeps the bipartitions that no other one beats on both the balance
(min(w1, w2) / W) and the number of buffers.
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

CALLS = {"sin", "cos", "tan", "asin", "acos", "atan", "atan2", "exp", "exp2", "exp10", "log", "log2",
         "log10", "pow", "fmod", "remainder", "sinh", "cosh", "tanh", "asinh", "acosh", "atanh"}


def parse(graph, loops):
    nodes, groups, rate, mins = {}, {}, {}, {}
    for line in open(graph):
        head, _, tail = line.partition(":")
        w = head.split()
        if not w:
            continue
        ch = [int(x) for x in tail.split()]
        if w[0] == "n":
            nodes[int(w[1])] = dict(kind=w[2], key=w[3], cls=int(w[5]), value=w[7], ch=ch)
        elif w[0] == "g":
            groups[int(w[1])] = ch
        elif w[0] == "v":
            for m in ch:
                rate[m] = int(w[1])
        elif w[0] == "m":
            mins[int(w[1])] = float(w[2])
    if loops != "-":
        for line in open(loops):
            head, _, tail = line.partition(":")
            w = head.split()
            if w and w[0] == "a":
                for m in tail.split():
                    rate[int(m)] = int(w[3])
    return nodes, groups, rate, mins


def weight(v):
    if v["kind"] == "AC":
        return max(0, len(v["ch"]) - 1)
    k = v["key"].split("#")[0]
    if k in ("BinOp/3", "BinOp/4"):
        return 4
    if k.startswith("X/"):
        return 8 if k.split("/")[1] in CALLS else 1
    if k.startswith("SigFIR/") or k.startswith("SigIIR/"):
        return max(1, 2 * len(v["ch"]) - 3)
    if k.startswith(("SigVBargraph", "SigHBargraph", "SigAttach")):
        return 0
    return 1


class Graph:
    def __init__(self, graph, loops, T, by_class=False):
        nodes, groups, rate, mins = parse(graph, loops)

        def resolve(n):
            seen = set()
            while nodes[n]["kind"] == "Proj" and n not in seen:
                seen.add(n)
                g, i = (int(x) for x in nodes[n]["value"].split("/"))
                n = groups[g][i]
            return n

        def fast(n):
            v = nodes[n]
            return v["kind"] not in ("Leaf", "In", "Proj") and rate.get(n, 2) == 2

        V = sorted({resolve(n) for n in nodes if fast(resolve(n))})
        ix = {n: i for i, n in enumerate(V)}
        preds = [set() for _ in V]      # ordering edges : a predecessor must come first
        for n in V:
            v = nodes[n]
            ch = v["ch"]
            if v["key"].startswith("SigDelay"):
                x, d = resolve(ch[0]), resolve(ch[1])
                dn = nodes[d]
                k = float(dn["value"]) if dn["kind"] == "Leaf" and dn["key"].startswith("Const") else mins.get(n)
                if (k is None or k < T) and x in ix:
                    preds[ix[n]].add(ix[x])
                if d in ix:
                    preds[ix[n]].add(ix[d])
            else:
                for c in ch:
                    r = resolve(c)
                    if r in ix:
                        preds[ix[n]].add(ix[r])
        self.n = len(V)
        self.V, self.ix, self.resolve = V, ix, resolve
        self.w = [weight(nodes[n]) for n in V]
        self.cls = [nodes[n]["cls"] for n in V]
        self.preds = preds
        self.by_class = by_class
        self.scc()

    def scc(self):
        n, succ = self.n, [[] for _ in range(self.n)]
        for v in range(n):
            for p in self.preds[v]:
                succ[p].append(v)
        if self.by_class:
            # the members of a class in one component : a cycle through them
            members = defaultdict(list)
            for v in range(n):
                members[self.cls[v]].append(v)
            for ms in members.values():
                for a, b in zip(ms, ms[1:] + ms[:1]):
                    if a != b:
                        succ[a].append(b)
        idx, low, onst, st, comp = [-1] * n, [0] * n, [False] * n, [], [-1] * n
        counter = ncomp = 0
        for root in range(n):
            if idx[root] >= 0:
                continue
            work = [(root, 0)]
            while work:
                v, i = work.pop()
                if i == 0:
                    idx[v] = low[v] = counter
                    counter += 1
                    st.append(v)
                    onst[v] = True
                for j in range(i, len(succ[v])):
                    w = succ[v][j]
                    if idx[w] < 0:
                        work.append((v, j + 1))
                        work.append((w, 0))
                        break
                    if onst[w]:
                        low[v] = min(low[v], idx[w])
                else:
                    if low[v] == idx[v]:
                        while True:
                            w = st.pop()
                            onst[w] = False
                            comp[w] = ncomp
                            if w == v:
                                break
                        ncomp += 1
                    if work:
                        u = work[-1][0]
                        low[u] = min(low[u], low[v])
        self.comp, self.m = comp, ncomp
        self.cw = [0] * ncomp
        self.csize = [0] * ncomp
        for v in range(n):
            self.cw[comp[v]] += self.w[v]
            self.csize[comp[v]] += 1
        cpred = [set() for _ in range(ncomp)]
        for v in range(n):
            for p in self.preds[v]:
                if comp[p] != comp[v]:
                    cpred[comp[v]].add(comp[p])
        self.cpred = cpred
        # the values read by another component : (component of the value, components that read it)
        readers = defaultdict(set)
        for v in range(n):
            for p in self.preds[v]:
                if comp[p] != comp[v]:
                    readers[p].add(comp[v])
        self.values = [(comp[u], sorted(r)) for u, r in readers.items()]
        self.value_nodes = [self.V[u] for u in readers]
        # ASAP and ALAP levels of the components
        csucc = [set() for _ in range(ncomp)]
        for c in range(ncomp):
            for p in cpred[c]:
                csucc[p].add(c)
        self.csucc = csucc
        order, indeg = [], [len(cpred[c]) for c in range(ncomp)]
        ready = [c for c in range(ncomp) if indeg[c] == 0]
        while ready:
            c = ready.pop()
            order.append(c)
            for s in csucc[c]:
                indeg[s] -= 1
                if indeg[s] == 0:
                    ready.append(s)
        assert len(order) == ncomp
        asap = [0] * ncomp
        for c in order:
            for p in cpred[c]:
                asap[c] = max(asap[c], asap[p] + 1)
        top = max(asap, default=0)
        alap = [top] * ncomp
        for c in reversed(order):
            for s in csucc[c]:
                alap[c] = min(alap[c], alap[s] - 1)
        self.asap, self.alap = asap, alap

    def buffers(self, S):
        return sum(1 for c, r in self.values if S[c] and any(not S[d] for d in r))

    def cut(self, sseed, tseed):
        """The minimum cut with the components sseed in the first loop and tseed in the second."""
        m, vals = self.m, self.values
        s, t = m + len(vals), m + len(vals) + 1
        big = len(vals) + 1
        rows, cols, caps = [], [], []

        def edge(a, b, c):
            rows.append(a)
            cols.append(b)
            caps.append(c)

        for c in range(m):
            for p in self.cpred[c]:
                edge(c, p, big)                 # c in the first loop => p too
        for k, (c, rd) in enumerate(vals):
            z = m + k
            edge(c, t, 1)                       # x_c
            edge(s, z, 1)                       # - prod x_d, through z
            for d in rd:
                edge(z, d, big)
        for c in sseed:
            edge(s, c, big)
        for c in tseed:
            edge(c, t, big)
        N = m + len(vals) + 2
        C = csr_matrix((np.array(caps, dtype=np.int32), (rows, cols)), shape=(N, N))
        C.sum_duplicates()
        F = maximum_flow(C, s, t).flow
        R = (C - F).tocsr()
        R.data[R.data < 0] = 0
        R.eliminate_zeros()
        seen = np.zeros(N, bool)
        seen[s] = True
        stack = [s]
        indptr, indices = R.indptr, R.indices
        while stack:
            u = stack.pop()
            for v in indices[indptr[u]:indptr[u + 1]]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        return [bool(x) for x in seen[:m]]

    def front(self):
        W = sum(self.cw)
        cands = {}
        for name, lev in (("asap", self.asap), ("alap", self.alap)):
            order = sorted(range(self.m), key=lambda c: (lev[c], c))
            pos_end, acc = {}, 0
            pos_start = {}
            for c in order:
                pos_start[c] = acc / W if W else 0
                acc += self.cw[c]
                pos_end[c] = acc / W if W else 0
            for b in [x / 20 for x in range(1, 20)]:
                for dl in (0.0, 0.05, 0.1, 0.2, 0.3):
                    ss = [c for c in order if pos_end[c] <= b - dl]
                    ts = [c for c in order if pos_start[c] >= b + dl]
                    if dl == 0.0:
                        ts = [c for c in order if c not in set(ss)]
                    if not ss or not ts:
                        continue
                    S = self.cut(ss, ts)
                    w1 = sum(self.cw[c] for c in range(self.m) if S[c])
                    if 0 < w1 < W:
                        key = tuple(S)
                        rec = cands.setdefault(key, dict(w1=w1, buffers=self.buffers(S), how=set(), S=key))
                        rec["how"].add(f"{name}:{b:.2f}:{dl:.2f}")
        recs = list(cands.values())
        for r in recs:
            r["balance"] = min(r["w1"], W - r["w1"]) / W
        front = [r for r in recs if not any(o is not r and o["balance"] >= r["balance"] and o["buffers"] <= r["buffers"]
                                            and (o["balance"] > r["balance"] or o["buffers"] < r["buffers"]) for o in recs)]
        front.sort(key=lambda r: r["balance"])
        return W, recs, front


def summary(G, T):
    W, recs, front = G.front()
    level = defaultdict(int)
    for c in range(G.m):
        level[G.asap[c]] += 1
    big = max(G.cw, default=0)
    return dict(nodes=G.n, comps=G.m, W=W, values=len(G.values), bigcomp=big / W if W else 0,
                width=max(level.values(), default=0), levels=len(level), cands=len(recs), front=front,
                recs=recs, classes=len(set(G.cls)))


def loops_of(G, rec, ids):
    """For the display : the loop (1 or 2) of every node id that is computed at every sample, and
    the node ids of the buffered values."""
    S = rec["S"]
    loop = {}
    for n in ids:
        r = G.resolve(n)
        if r in G.ix:
            loop[n] = 1 if S[G.comp[G.ix[r]]] else 2
    buf = [G.value_nodes[k] for k, (c, rd) in enumerate(G.values) if S[c] and any(not S[d] for d in rd)]
    return loop, buf


def best(recs, least, order_only=False):
    """The fewest buffers of a bipartition of balance at least least ; order_only : among the cuts
    along an order (delta = 0)."""
    ok = [r for r in recs if r["balance"] >= least and (not order_only or any(h.endswith(":0.00") for h in r["how"]))]
    return min(ok, key=lambda r: r["buffers"]) if ok else None


def main():
    args = sys.argv[1:]
    T = 128
    by_class = "--classes" in args
    args = [a for a in args if a != "--classes"]
    if "-T" in args:
        i = args.index("-T")
        T = int(args[i + 1])
        del args[i:i + 2]
    if args[0] == "--corpus":
        d, out = Path(args[1]), args[2]
        with open(out, "w") as o:
            o.write("program\tnodes\tclasses\tcomps\tlevels\twidth\tW\tvalues\tbigcomp\tcands\tfront"
                    "\tbuf_b10\tbuf_b25\tbuf_b40\torder_b25\torder_b40\tbest_balance\tfront_points\n")
            for g in sorted(d.glob("*.txt")):
                lp = d / (g.name[:-4] + "-b0.loops")
                G = Graph(g, lp if lp.exists() else "-", T, by_class)
                if sum(G.cw) == 0:
                    continue
                s = summary(G, T)
                b = {x: best(s["recs"], x / 100) for x in (10, 25, 40)}
                b0 = {x: best(s["recs"], x / 100, True) for x in (25, 40)}
                pts = " ".join(f"{r['balance']:.3f}/{r['buffers']}" for r in s["front"])
                top = max((r["balance"] for r in s["front"]), default=0)
                o.write("\t".join(str(x) for x in [g.name[:-4], s["nodes"], s["classes"], s["comps"], s["levels"],
                                                   s["width"], s["W"], s["values"], f"{s['bigcomp']:.3f}", s["cands"],
                                                   len(s["front"])]
                                  + [b[x]["buffers"] if b[x] else "-" for x in (10, 25, 40)]
                                  + [b0[x]["buffers"] if b0[x] else "-" for x in (25, 40)]
                                  + [f"{top:.3f}", pts]) + "\n")
                o.flush()
    else:
        G = Graph(args[0], args[1], T, by_class)
        s = summary(G, T)
        print(f"nodes {s['nodes']} classes {s['classes']} components {s['comps']} levels {s['levels']} "
              f"width {s['width']} W {s['W']} values {s['values']} biggest component {s['bigcomp']:.3f} "
              f"candidates {s['cands']}")
        print("balance\tw1\tbuffers\thow")
        for r in s["front"]:
            print(f"{r['balance']:.3f}\t{r['w1']}\t{r['buffers']}\t{' '.join(sorted(r['how'])[:4])}")


if __name__ == "__main__":
    import threading
    sys.setrecursionlimit(100000)
    threading.stack_size(256 << 20)
    th = threading.Thread(target=main)
    th.start()
    th.join()
