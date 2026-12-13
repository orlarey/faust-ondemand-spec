# The prototype of -vsig-cpp-fuse-budget : verification, size of compute() and time of the
# tile emitter, for each budget, against the budget 0 (the code of ../compression/).
# Usage : python3 fusion.py > fusion-synthese.txt   (in this directory)
import csv
import math


def gm(x):
    return math.exp(sum(math.log(v) for v in x) / len(x))


def check(path):
    rows = [l.rstrip("\n").split("\t") for l in open(path)]
    bad, worst, who = [], 0.0, "-"
    for r in rows:
        if len(r) < 13 or r[2] != "check" or r[8] == "nonfinite-mismatch":
            bad.append(r[0])
            continue
        for v in (float(r[7]), float(r[11]), float(r[12])):  # VsigDsp, VsigTDsp, VsigMDsp
            if v > worst:
                worst, who = v, r[0]
    return len(rows), bad, worst, who


base = {}
with open("../compression/tailles.tsv") as f:
    for r in csv.reader(f, delimiter="\t"):
        if r[1] == "d1" and r[3].isdigit():
            base[r[0]] = (int(r[2]), int(r[3]))


def sizes(path):
    s = {}
    with open(path) as f:
        for r in csv.reader(f, delimiter="\t"):
            if r[3].isdigit():
                s[(r[0], r[1])] = (int(r[2]), int(r[3]))
    return s


def times(path):
    t = {}
    for l in open(path):
        r = l.rstrip("\n").split("\t")
        rest = r[2:]
        i = rest.index("bench")
        c = rest.index("check")
        t[(r[0], r[1])] = ([float(x) for x in rest[i + 1:i + 7]], float(rest[c + 9]))
    return t


for binary, ver, szf, tmf, budgets in [
        ("90433ba (cost unweighted)", "fusion-verification-90433ba-b1e6.tsv", "fusion-tailles-90433ba.tsv",
         "fusion-temps-90433ba.tsv", ["b2", "b8", "b1000000"]),
        ("6bce67a (cost weighted)", "fusion-verification-6bce67a-b8.tsv", "fusion-tailles-6bce67a.tsv",
         "fusion-temps-6bce67a.tsv", ["b2", "b8", "b32"])]:
    print(f"== {binary}")
    n, bad, worst, who = check(ver)
    print(f"check ({ver}) : {n} programs, {len(bad)} failures, largest relative error {worst:g} ({who})")
    s = sizes(szf)
    print("budget\tprograms\tS_vec_budget/S_vec_0\tS_scal_unchanged\tsmaller\tlarger\tS_vec<S_scal")
    for b in budgets:
        ok = [p for p in base if (p, b) in s]
        s0 = sum(base[p][1] for p in ok)
        sb = sum(s[(p, b)][1] for p in ok)
        same = all(s[(p, b)][0] == base[p][0] for p in ok)
        print(f"{b[1:]}\t{len(ok)}\t{sb / s0:.3f}\t{same}\t{sum(s[(p, b)][1] < base[p][1] for p in ok)}"
              f"\t{sum(s[(p, b)][1] > base[p][1] for p in ok)}\t{sum(s[(p, b)][1] < base[p][0] for p in ok)}")
    try:
        t = times(tmf)
    except FileNotFoundError:
        print("times : not measured\n")
        continue
    progs = sorted(p for p, b in t if b == "0" and (p, "8") in t)
    r = [t[(p, "8")][0][4] / t[(p, "0")][0][4] for p in progs]
    rs = [t[(p, "8")][0][0] / t[(p, "0")][0][0] for p in progs]
    rm = [t[(p, "8")][0][5] / t[(p, "0")][0][5] for p in progs]
    print(f"times, budget 8 against 0, the {len(progs)} programs whose code the budget 8 changes :")
    print(f"  VsigTDsp : geometric mean {gm(r):.3f}, median {sorted(r)[len(r) // 2]:.3f}, "
          f"min {min(r):.3f}, max {max(r):.3f} ; faster by 5 % or more {sum(x <= 0.95 for x in r)}, "
          f"slower by 5 % or more {sum(x >= 1.05 for x in r)}")
    print(f"  VsigMDsp (mixed) : geometric mean {gm(rm):.3f}")
    print(f"  ScalDsp (unchanged code, the noise) : geometric mean {gm(rs):.3f}, min {min(rs):.3f}, max {max(rs):.3f}")
    print(f"  largest relative error of VsigTDsp in the bench runs : {max(t[(p, b)][1] for p in progs for b in '08'):g}")
    for b in "08":
        print(f"  budget {b} : VsigTDsp faster than ScalDsp for {sum(t[(p, b)][0][4] < t[(p, b)][0][0] for p in progs)} programs, "
              f"geometric mean VsigTDsp/ScalDsp {gm([t[(p, b)][0][4] / t[(p, b)][0][0] for p in progs]):.3f}")
    srt = sorted(zip(r, progs))
    print("  largest gains and losses (ratio, VsigTDsp ns budget 0 -> 8, ScalDsp ns) :")
    for x, p in srt[:5] + srt[-5:]:
        print(f"    {x:.3f}\t{p.split('/')[-1]}\t{t[(p, '0')][0][4]} -> {t[(p, '8')][0][4]}\t{t[(p, '0')][0][0]}")
    print()
