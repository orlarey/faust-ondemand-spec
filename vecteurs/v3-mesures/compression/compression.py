# Compression of the scalar normal form by the classes : for each setting, the
# description lengths L_scal and L_vec summed over the corpus, their ratio C, the
# distribution of C per program, and the per-program choice of the best depth.
# Usage : python3 compression.py > compression.tsv   (in this directory)
import csv
import statistics

SETTINGS = ["A", "d1", "d2", "d3", "d4", "dinf"]
DEPTHS = ["d1", "d2", "d3", "d4", "dinf"]


def load(name):
    with open(f"mesures-{name}.tsv") as f:
        return {r["prog"]: r for r in csv.DictReader(f, delimiter="\t")}


S = {n: load(n) for n in SETTINGS}
progs = sorted(S["d1"])
assert all(sorted(S[n]) == progs for n in SETTINGS), "the settings do not cover the same programs"
assert all(S[n][p]["ok"] == "1" for n in SETTINGS for p in progs), "a program fails the check"

print("setting\tprograms\tL_scal\tL_vec\tbodies\trouting\tC\tC_median\tC_q1\tC_q3\tC_max\tC_eq_1\tC_ge_2")
for n in SETTINGS:
    ls = sum(int(S[n][p]["lscal"]) for p in progs)
    lv = sum(int(S[n][p]["lvec"]) for p in progs)
    k = sum(int(S[n][p]["classes"]) for p in progs)
    c = sorted(float(S[n][p]["compress"]) for p in progs)
    q1, med, q3 = statistics.quantiles(c, n=4)
    print(f"{n}\t{len(progs)}\t{ls}\t{lv}\t{k}\t{lv - k}\t{ls / lv:.3f}\t{med:.3f}\t{q1:.3f}\t{q3:.3f}\t{max(c):.3f}"
          f"\t{sum(x == 1.0 for x in c)}\t{sum(x >= 2.0 for x in c)}")

# the best depth per program, by L_vec (ties go to the smallest depth)
ls = sum(int(S["d1"][p]["lscal"]) for p in progs)
best, wins = 0, {d: 0 for d in DEPTHS}
for p in progs:
    lv = [int(S[d][p]["lvec"]) for d in DEPTHS]
    m = min(lv)
    best += m
    wins[DEPTHS[lv.index(m)]] += 1
print(f"best_depth_per_program\t{len(progs)}\t{ls}\t{best}\t-\t-\t{ls / best:.3f}\t-\t-\t-\t-\t-\t-")
print("# programs whose smallest L_vec is first reached at : " + ", ".join(f"{d} {wins[d]}" for d in DEPTHS))
