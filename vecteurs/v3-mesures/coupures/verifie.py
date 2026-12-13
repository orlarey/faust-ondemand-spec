#!/usr/bin/env python3
r"""verifie.py <dir> [--fault] [--classes] : checks coupe.py against an exhaustive search.

For every program <name>.txt of <dir> (with <name>-b0.loops if any) whose per-sample graph has at most 16 components, and for every
pair of seeds that coupe.py tries, the cut must be closed upstream, contain the first seed,
avoid the second, and have the fewest buffers among all such sets, found by enumerating the
2^m subsets. --fault gives the cut a price per edge (one per reading component) in place of
the price per value, a planted error that the check must report.
"""
import sys
from pathlib import Path

import coupe


def exhaustive(G, ss, ts):
    best = None
    for mask in range(1 << G.m):
        S = [bool(mask >> c & 1) for c in range(G.m)]
        if any(not S[c] for c in ss) or any(S[c] for c in ts):
            continue
        if any(S[c] and not S[p] for c in range(G.m) for p in G.cpred[c]):
            continue
        b = G.buffers(S)
        best = b if best is None else min(best, b)
    return best


def main():
    d, fault = Path(sys.argv[1]), "--fault" in sys.argv
    progs = checks = bad = 0
    for g in sorted(d.glob("*.txt")):
        lp = d / (g.name[:-4] + "-b0.loops")
        G = coupe.Graph(g, lp if lp.exists() else "-", 128, "--classes" in sys.argv)
        if G.m > 16 or G.m < 2 or sum(G.cw) == 0:
            continue
        true_values = G.values
        cut_values = [(c, [x]) for c, r in true_values for x in r] if fault else true_values
        progs += 1
        W = sum(G.cw)
        for lev in (G.asap, G.alap):
            order = sorted(range(G.m), key=lambda c: (lev[c], c))
            acc, pe, ps = 0, {}, {}
            for c in order:
                ps[c] = acc / W
                acc += G.cw[c]
                pe[c] = acc / W
            for b in [x / 20 for x in range(1, 20)]:
                for dl in (0.0, 0.05, 0.1, 0.2, 0.3):
                    ss = [c for c in order if pe[c] <= b - dl]
                    ts = [c for c in order if ps[c] >= b + dl] if dl else [c for c in order if c not in set(ss)]
                    if not ss or not ts:
                        continue
                    G.values = cut_values
                    S = G.cut(ss, ts)
                    G.values = true_values
                    checks += 1
                    closed = not any(S[c] and not S[p] for c in range(G.m) for p in G.cpred[c])
                    seeds = all(S[c] for c in ss) and not any(S[c] for c in ts)
                    got = G.buffers(S)
                    want = exhaustive(G, ss, ts)
                    if not (closed and seeds and got == want):
                        bad += 1
                        if bad <= 5:
                            print(f"MISMATCH {g.name} seeds {len(ss)}/{len(ts)} closed {closed} seeds {seeds} cut {got} exhaustive {want}")
    print(f"{progs} programs with 2 to 16 components, {checks} cuts checked, {bad} mismatches")
    sys.exit(1 if bad else 0)


main()
