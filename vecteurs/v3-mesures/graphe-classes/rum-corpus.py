#!/usr/bin/env python3
"""Does the RUM cost of the loops order the budgets 0 and 8 of the tile emitter as the
measured times do ?  The differential use of RUM-SPEC.md, section 9.1 : sign agreement on
pairs of the same program, a pair whose measured gap is under a threshold being undecidable.

Usage : python3 rum-corpus.py <exports dir> <times.tsv> [R U M VL]
  <exports dir> : <name>.txt (-vsig-export) and <name>-b0.loops, <name>-b8.loops, where <name>
                  is the path of the program under faust-vectoriel, / replaced by _
  <times.tsv>   : ../chaines/fusion-temps-6bce67a.tsv (tests/vectorize/codegen/bench1.sh)
Writes one line per program on stdout, then the agreement on stderr.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rum  # noqa: E402


def times(path):
    t = {}
    for line in open(path):
        r = line.rstrip("\n").split("\t")
        rest = r[2:]
        i = rest.index("bench")
        b = [float(x) for x in rest[i + 1:i + 7]]
        t[(r[0], r[1])] = b
    return t


def main():
    src, tpath = sys.argv[1], sys.argv[2]
    M = dict(rum.MACHINE)
    for k, v in zip(["R", "U", "M", "VL"], sys.argv[3:]):
        M[k] = int(v)
    T = times(tpath)
    progs = sorted(p for p, b in T if b == "0" and (p, "8") in T)
    print("program\tcost0\tcost8\tloops0\tloops8\tvsigT0\tvsigT8\tscal0\tscal8")
    rows = []
    for p in progs:
        name = p.split("/faust-vectoriel/")[1][:-4].replace("/", "_")
        g = os.path.join(src, name + ".txt")
        c, n = {}, {}
        for b in ("0", "8"):
            L = rum.Program(g, os.path.join(src, "%s-b%s.loops" % (name, b))).loops(M)
            c[b] = sum(r["cost"] for r in L.values())
            n[b] = len(L)
        t0, t8 = T[(p, "0")], T[(p, "8")]
        rows.append((name, c["0"], c["8"], n["0"], n["8"], t0[4], t8[4], t0[0], t8[0]))
        print("\t".join(str(round(x, 3)) if isinstance(x, float) else str(x) for x in rows[-1]))
    # the agreement of the signs, the gap of the measured times of VsigTDsp above a threshold
    for th in (0.0, 0.02, 0.05, 0.10):
        agree = disagree = undecided = tie = 0
        for name, c0, c8, n0, n8, v0, v8, s0, s8 in rows:
            dt = math.log(v8 / v0)
            if abs(dt) <= th:
                undecided += 1
                continue
            if c8 == c0:
                tie += 1
                continue
            if (c8 < c0) == (dt < 0):
                agree += 1
            else:
                disagree += 1
        print(f"threshold {th:.2f} : {agree} agree, {disagree} disagree, {tie} equal costs, "
              f"{undecided} under the threshold (machine R={M['R']} U={M['U']} M={M['M']} VL={M['VL']})",
              file=sys.stderr)
    # the same with the number of loops as the predictor, for comparison
    for th in (0.02, 0.05):
        a = d = e = 0
        for name, c0, c8, n0, n8, v0, v8, s0, s8 in rows:
            dt = math.log(v8 / v0)
            if abs(dt) <= th:
                continue
            if n8 == n0:
                e += 1
            elif (n8 < n0) == (dt < 0):
                a += 1
            else:
                d += 1
        print(f"number of loops, threshold {th:.2f} : {a} agree, {d} disagree, {e} equal", file=sys.stderr)


if __name__ == "__main__":
    # deep expressions : a large recursion limit, on a thread with a large stack
    import threading
    sys.setrecursionlimit(1000000)
    threading.stack_size(512 << 20)
    t = threading.Thread(target=main)
    t.start()
    t.join()
