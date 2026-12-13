#!/usr/bin/env python3
"""The RUM quantities of the loops of the tile emitter of V_N.

The model is the one of the scalar backend -lang ocpp -ls (faust-migration, RUM-SPEC.md and
CSFUSE.md; compiler/generator/compile_scal.cpp, modelSchedule and blockCostShadow) applied to
the loops that -vsig-cpp emits, as -vsig-cpp-loops describes them.

The body of a loop, one iteration :
- a tile loop T<a> computes, for one lane j of the array a and one vector of VL samples, the
  expression of that lane, with the arrays substituted in it ; one body per lane, each run
  N / VL times per tile of N samples ;
- a sample loop S<k> computes, for one sample, every lane of the arrays of its cycle, with
  the arrays substituted in them ; one body, run N times per tile, without SIMD.

Inside a body, as in blockCostShadow :
- a value computed in the body is an op (an n-ary sum or product : n - 1 ops) ;
- a constant or a slow value (a control, an array computed once per block) is an op without
  dependence, a live value ;
- a value of an array stored outside the body, or a read through a delay line, is a load,
  one slot (W_load = 1) ; a delay by a value that is not a constant depends on that value ;
- an input is free ;
- a value read while it is being computed (a recursion closed without a delay node) is the
  read of its state, a load ;
- a function of the C library is a call (sin, cos, ..., pow, fmod, and % on reals).
The same node is computed once per body : the C++ compiler eliminates a repeated expression.

modelSchedule, the greedy list scheduler with its three regimes, gives the cycles, the peak
of live values and overR (the sum over the cycles of the live values above R).  The cost of
a loop for one tile is iterations * (cycles + W_spill * overR) + C_L, summed over its bodies.

Usage : python3 rum.py <graph.txt> <loops> [R U M VL]   (prints one line per loop)
"""
import math
import sys
from collections import defaultdict

CALLS = {"sin", "cos", "tan", "asin", "acos", "atan", "atan2", "exp", "exp2", "exp10", "log", "log2",
         "log10", "pow", "fmod", "remainder", "sinh", "cosh", "tanh", "asinh", "acosh", "atanh"}

# the machine : the RUM profile adapted to the measurement machine (x86-64, AVX-512, clang
# -O3 -march=native, which prefers vectors of 256 bits : 8 floats, 32 ymm registers)
MACHINE = dict(R=24, U=4, M=2, VL=8, RCALLEE=0, W_SPILL=4, C_L=20, S=12, OPS=1024)


def parse_graph(path):
    nodes, groups, outputs = {}, {}, []
    for line in open(path):
        head, _, tail = line.partition(":")
        w = head.split()
        if not w:
            continue
        ch = [int(x) for x in tail.split()]
        if w[0] == "n":
            nodes[int(w[1])] = dict(kind=w[2], key=w[3], cls=int(w[5]), value=w[7], ch=ch)
        elif w[0] == "g":
            groups[int(w[1])] = ch
        elif w[0] == "o":
            outputs = ch
    return nodes, groups, outputs


def parse_loops(path):
    tile, arr, info = 64, {}, {}
    for line in open(path):
        head, _, tail = line.partition(":")
        w = head.split()
        if not w:
            continue
        if w[0] == "#":
            tile = int(w[2])
        elif w[0] == "a":
            a = int(w[1])
            info[a] = dict(cls=int(w[2]), rate=int(w[3]), where=w[4], why=w[5],
                           loops=[] if w[6] == "-" else w[6].split(","), members=[int(m) for m in tail.split()])
            for m in info[a]["members"]:
                arr[m] = a
        elif w[0] == "r":
            info[int(w[1])]["readers"] = [int(x) for x in tail.split()]
    return tile, arr, info


class Body:
    """The ops of one body, in an order where every dependence comes first."""

    def __init__(self):
        self.deps, self.call, self.kind = [], [], []

    def op(self, deps, call=False, kind="op"):
        self.deps.append([d for d in deps if d is not None and d >= 0])
        self.call.append(call)
        self.kind.append(kind)
        return len(self.deps) - 1


def model_schedule(body, R, U, RCALLEE):
    """modelSchedule of compile_scal.cpp : (cycles, overR, peak)."""
    n = len(body.deps)
    pending = [0] * n
    consumers = [0] * n
    users = [[] for _ in range(n)]
    for k in range(n):
        for d in body.deps[k]:
            pending[k] += 1
            consumers[d] += 1
            users[d].append(k)
    height = [0] * n
    for k in range(n - 1, -1, -1):
        for u in users[k]:
            height[k] = max(height[k], height[u] + 1)
    remaining = consumers[:]
    emitted = [False] * n
    birth = [0] * n
    live = done = cycles = peak = overR = 0
    ready = [k for k in range(n) if pending[k] == 0]
    while done < n:
        this = []
        now = ready[:]
        slot = 0
        while slot < U and now:
            best, bscore = -1, None
            for c, k in enumerate(now):
                freed = sum(1 for d in body.deps[k] if remaining[d] == 1)
                creates = 1 if consumers[k] > 0 else 0
                if live >= R + U:
                    age = max([done - birth[d] for d in body.deps[k] if remaining[d] > 0], default=0)
                    score = 1000 * (freed - creates) + min(age, 900)
                elif live >= R:
                    score = 1000 * (freed - creates) + height[k]
                else:
                    score = 1000 * height[k] + freed
                if body.call[k] and live > RCALLEE:
                    score -= 500000
                if bscore is None or score > bscore:
                    best, bscore = c, score
            k = now.pop(best)
            emitted[k] = True
            birth[k] = done
            done += 1
            this.append(k)
            slot += 1
            for d in body.deps[k]:
                remaining[d] -= 1
                if remaining[d] == 0:
                    live -= 1
            if consumers[k] > 0:
                live += 1
        nr = [k for k in ready if not emitted[k]]
        for k in this:
            for u in users[k]:
                pending[u] -= 1
                if pending[u] == 0:
                    nr.append(u)
        ready = nr
        if not this and not ready and done < n:
            raise RuntimeError("model_schedule : no progress")
        cycles += 1
        overR += max(0, live - R)
        peak = max(peak, live)
    return cycles, overR, peak


class Program:
    def __init__(self, graph, loops):
        self.nodes, self.groups, self.outputs = parse_graph(graph)
        self.tile, self.arr, self.info = parse_loops(loops)

    def resolve(self, n):
        """A projection X_g.i is the value of the definition i of the group g."""
        seen = set()
        while self.nodes[n]["kind"] == "Proj" and n not in seen:
            seen.add(n)
            g, i = (int(x) for x in self.nodes[n]["value"].split("/"))
            n = self.groups[g][i]
        return n

    def head(self, n):
        return self.nodes[n]["key"].split("#")[0]

    def build(self, roots, loop):
        """The body that computes the nodes roots in the loop."""
        B = Body()
        memo = {}
        loads = set()  # the arrays (and lines) read from memory
        stats = defaultdict(int)

        def inside(n):
            a = self.arr.get(n)
            if a is None:
                return False
            I = self.info[a]
            if n in roots:
                return True
            if I["where"] in ("subst", "recomp", "sample") and loop in I["loops"]:
                return True
            return False

        def load(key, stream, deps=()):
            if key in memo:
                return memo[key]
            loads.add(stream)
            stats["loads"] += 1
            memo[key] = B.op(list(deps), kind="load")
            return memo[key]

        busy = set()

        def sw(n):
            n = self.resolve(n)
            if n in memo:
                return memo[n]
            if n in busy:
                # a value read again while it is being computed : the read of a recursion, its
                # previous sample, from its state
                return load(("state", n), ("arr", self.arr.get(n)))
            v = self.nodes[n]
            a = self.arr.get(n)
            I = self.info.get(a) if a is not None else None
            k = self.head(n)
            if v["kind"] == "In":
                memo[n] = None  # free, as in blockCostShadow
                return None
            if v["kind"] == "Leaf" or (I is not None and I["rate"] < 2):
                stats["slow"] += 1
                memo[n] = B.op([], kind="slow")
                return memo[n]
            if k == "SigDelay":
                x, d = v["ch"]
                dn = self.nodes[d]
                if dn["kind"] == "Leaf" and dn["key"].startswith("Const") and float(dn["value"]) == 0:
                    memo[n] = sw(x)
                    return memo[n]
                xr = self.resolve(x)
                dep = [] if self.nodes[d]["kind"] == "Leaf" else [sw(d)]
                memo[n] = load(("line", n), ("line", self.arr.get(xr)), dep)
                return memo[n]
            if not inside(n):
                return load(("arr", n), ("arr", a))
            busy.add(n)
            deps = [sw(c) for c in v["ch"]]
            busy.discard(n)
            if v["kind"] == "AC":
                acc = deps[0] if deps else None
                for d in deps[1:]:
                    acc = B.op([acc, d])
                    stats["ops"] += 1
                memo[n] = acc
                return acc
            call = (k.startswith("X/") and k.split("/")[1] in CALLS) or \
                   (k == "BinOp/4" and v["key"].endswith("#1"))
            stats["ops"] += 1
            stats["calls"] += call
            memo[n] = B.op(deps, call=call)
            return memo[n]

        for r in sorted(roots):
            sw(r)
        return B, stats, loads

    def loops(self, M=MACHINE):
        """One record per loop : its kind, lanes, the bodies and the RUM quantities."""
        byloop = defaultdict(list)
        for a, I in self.info.items():
            if I["where"] in ("tile", "sample"):
                for l in I["loops"]:
                    byloop[l].append(a)
        out = {}
        N, VL = self.tile, M["VL"]
        for l, arrays in byloop.items():
            written = {("arr", a) for a in arrays}
            if l[0] == "T":
                a = arrays[0]
                bodies = [([m], N / VL) for m in self.info[a]["members"]]
                if self.nodes[self.info[a]["members"][0]]["kind"] == "In":
                    bodies = []  # the copy of an input : nothing the model counts
            else:
                roots = [m for a in arrays for m in self.info[a]["members"]]
                bodies = [(roots, N)]
            rec = dict(kind=l[0], arrays=len(arrays), lanes=sum(len(self.info[a]["members"]) for a in arrays),
                       iters=0, ops=0, loads=0, slow=0, calls=0, cycles=0, overR=0, peak=0, aluMII=0, memMII=0,
                       cost=M["C_L"], streams=0)
            streams = set(written)
            for roots, it in bodies:
                B, st, loads = self.build(set(roots), l)
                cyc, ovr, pk = model_schedule(B, M["R"], M["U"], M["RCALLEE"]) if B.deps else (0, 0, 0)
                streams |= loads
                rec["iters"] += it
                rec["ops"] += st["ops"]
                rec["loads"] += st["loads"]
                rec["slow"] += st["slow"]
                rec["calls"] += st["calls"]
                rec["cycles"] += cyc
                rec["overR"] += ovr
                rec["peak"] = max(rec["peak"], pk)
                rec["aluMII"] += math.ceil((st["ops"] + st["slow"]) / M["U"])
                rec["memMII"] += math.ceil(st["loads"] / M["M"])
                rec["cost"] += it * (cyc + M["W_SPILL"] * ovr)
            rec["streams"] = len(streams)
            rec["bodies"] = len(bodies)
            rec["over"] = [w for w, bad in (("R", rec["peak"] > M["R"]), ("S", rec["streams"] > M["S"]),
                                            ("ops", rec["ops"] / max(1, len(bodies)) > M["OPS"])) if bad]
            out[l] = rec
        return out


def main():
    M = dict(MACHINE)
    for k, v in zip(["R", "U", "M", "VL"], sys.argv[3:]):
        M[k] = int(v)
    P = Program(sys.argv[1], sys.argv[2])
    L = P.loops(M)
    print("loop\tkind\tarrays\tlanes\tbodies\titers\tops\tloads\tslow\tcalls\tcycles\toverR\tpeak\tstreams\tcost\tover")
    for l in sorted(L, key=lambda x: (x[0], int(x[1:]))):
        r = L[l]
        print("\t".join(str(x) for x in [l, r["kind"], r["arrays"], r["lanes"], r["bodies"], r["iters"], r["ops"],
                                          r["loads"], r["slow"], r["calls"], r["cycles"], r["overR"], r["peak"],
                                          r["streams"], round(r["cost"]), ",".join(r["over"]) or "-"]))
    print("total cost", round(sum(r["cost"] for r in L.values())))


if __name__ == "__main__":
    # deep expressions : a large recursion limit, on a thread with a large stack
    import threading
    sys.setrecursionlimit(1000000)
    threading.stack_size(512 << 20)
    t = threading.Thread(target=main)
    t.start()
    t.join()
