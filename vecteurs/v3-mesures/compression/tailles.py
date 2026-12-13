# Does the compression C = L_scal / L_vec predict the size of the code ?
# Reads tailles.tsv (taille-corpus.sh) and mesures-d<d>.tsv ; prints, per depth, the
# summed sizes of compute(), then the rank correlations over the programs, and the
# agreement between the order of L_vec and the order of the size across depths.
# Usage : python3 tailles.py [tailles.tsv] > tailles-synthese.txt   (in this directory)
import csv
import math
import sys

DEPTHS = ["d1", "d2", "d3", "d4", "dinf"]


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def fit(cols, y):
    # least squares y ~ sum a_k cols_k (no constant), by the normal equations ; R² against the mean
    m = len(cols)
    A = [[sum(ci * cj for ci, cj in zip(cols[i], cols[j])) for j in range(m)] for i in range(m)]
    b = [sum(ci * yi for ci, yi in zip(cols[i], y)) for i in range(m)]
    for i in range(m):  # Gauss elimination, m <= 3
        for k in range(i + 1, m):
            f = A[k][i] / A[i][i]
            for j in range(i, m):
                A[k][j] -= f * A[i][j]
            b[k] -= f * b[i]
    a = [0.0] * m
    for i in reversed(range(m)):
        a[i] = (b[i] - sum(A[i][j] * a[j] for j in range(i + 1, m))) / A[i][i]
    pred = [sum(a[k] * cols[k][i] for k in range(m)) for i in range(len(y))]
    my = sum(y) / len(y)
    r2 = 1 - sum((p - t) ** 2 for p, t in zip(pred, y)) / sum((t - my) ** 2 for t in y)
    return a, r2


size = {}
with open(sys.argv[1] if len(sys.argv) > 1 else "tailles.tsv") as f:
    for row in csv.reader(f, delimiter="\t"):
        prog, tag, s, v, loops = (x.strip() for x in row)
        if s.isdigit() and v.isdigit() and loops.isdigit():
            size[(prog, tag)] = (int(s), int(v), int(loops))
meas = {}
for d in DEPTHS:
    with open(f"mesures-{d}.tsv") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            meas[(r["prog"], d)] = r
progs = sorted({p for p, _ in size if all((p, d) in size for d in DEPTHS)})
missing = sorted({p for p, _ in meas} - set(progs))
print(f"programs measured at every depth : {len(progs)} ; without a size at some depth : {len(missing)}")
for p in missing:
    print(f"  no size : {p}")

print("\ndepth\tsum_S_scal\tsum_S_vec\tS_scal/S_vec\tsum_L_scal/sum_L_vec\tprograms_S_vec<S_scal\tsum_loops")
for d in DEPTHS:
    ss = sum(size[(p, d)][0] for p in progs)
    sv = sum(size[(p, d)][1] for p in progs)
    ls = sum(int(meas[(p, d)]["lscal"]) for p in progs)
    lv = sum(int(meas[(p, d)]["lvec"]) for p in progs)
    smaller = sum(size[(p, d)][1] < size[(p, d)][0] for p in progs)
    loops = sum(size[(p, d)][2] for p in progs)
    print(f"{d}\t{ss}\t{sv}\t{ss / sv:.3f}\t{ls / lv:.3f}\t{smaller}\t{loops}")

print("\nrank correlations over the programs (Spearman), and fits without constant (R²)")
for d in DEPTHS:
    S = [size[(p, d)][0] for p in progs]
    V = [size[(p, d)][1] for p in progs]
    Lp = [size[(p, d)][2] for p in progs]
    Ls = [int(meas[(p, d)]["lscal"]) for p in progs]
    Lv = [int(meas[(p, d)]["lvec"]) for p in progs]
    K = [int(meas[(p, d)]["classes"]) for p in progs]
    C = [float(meas[(p, d)]["compress"]) for p in progs]
    R = [s / v for s, v in zip(S, V)]
    a1, r1 = fit([Lv], V)
    a2, r2 = fit([Lv, Lp], V)
    a3, r3 = fit([Ls], S)
    print(f"{d} : rho(C, S_scal/S_vec) = {spearman(C, R):.3f} ; rho(L_vec, S_vec) = {spearman(Lv, V):.3f} ; "
          f"rho(loops, S_vec) = {spearman(Lp, V):.3f} ; rho(K, S_vec) = {spearman(K, V):.3f} ; "
          f"rho(L_scal, S_scal) = {spearman(Ls, S):.3f}")
    print(f"     S_vec ~ {a1[0]:.1f} L_vec (R² {r1:.3f}) ; S_vec ~ {a2[0]:.1f} L_vec + {a2[1]:.1f} loops (R² {r2:.3f}) ; "
          f"S_scal ~ {a3[0]:.1f} L_scal (R² {r3:.3f})")

# across depths, for one program : does a smaller L_vec give a smaller S_vec ?
agree = disagree = 0
for p in progs:
    for i in range(len(DEPTHS)):
        for j in range(i + 1, len(DEPTHS)):
            a, b = DEPTHS[i], DEPTHS[j]
            dl = int(meas[(p, a)]["lvec"]) - int(meas[(p, b)]["lvec"])
            ds = size[(p, a)][1] - size[(p, b)][1]
            if dl == 0 or ds == 0:
                continue
            if (dl > 0) == (ds > 0):
                agree += 1
            else:
                disagree += 1
print(f"\npairs of depths of one program where L_vec and S_vec both differ : {agree + disagree} ; "
      f"same order : {agree} ; opposite order : {disagree}")

# at d = 1 : the size ratio by bands of C
print("\nd1 : S_scal/S_vec by bands of C")
print("band\tprograms\tmedian_S_scal/S_vec\tmax\tS_vec<S_scal")
bands = [(1.0, 1.0), (1.0001, 1.5), (1.5, 2.5), (2.5, 4.0), (4.0, 8.0), (8.0, 1e9)]
for lo, hi in bands:
    sel = [p for p in progs if lo <= float(meas[(p, "d1")]["compress"]) <= hi and
           (hi == lo or float(meas[(p, "d1")]["compress"]) < hi or hi == 1e9)]
    if not sel:
        continue
    r = sorted(size[(p, "d1")][0] / size[(p, "d1")][1] for p in sel)
    small = sum(size[(p, "d1")][1] < size[(p, "d1")][0] for p in sel)
    name = "C = 1" if lo == hi else f"{lo:g} <= C < {hi:g}" if hi < 1e9 else f"C >= {lo:g}"
    print(f"{name}\t{len(sel)}\t{r[len(r) // 2]:.2f}\t{r[-1]:.2f}\t{small}")
print("\nd1 : programs whose compute() is smaller with the classes")
for p in progs:
    s, v, l = size[(p, "d1")]
    if v < s:
        print(f"  {p.split('/')[-1]}\tC {float(meas[(p, 'd1')]['compress']):.2f}\tS_scal {s}\tS_vec {v}\tloops {l}")
