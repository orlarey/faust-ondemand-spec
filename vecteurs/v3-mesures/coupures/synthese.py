#!/usr/bin/env python3
"""synthese.py <nodes.tsv> <classes.tsv> : the summary of two runs of coupe.py --corpus, the
first on the nodes, the second with the classes kept whole, over the same programs."""
import statistics
import sys


def read(path):
    rows = {}
    with open(path) as f:
        hdr = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(hdr, line.rstrip("\n").split("\t")))
            rows[r["program"]] = r
    return rows


def num(x):
    return None if x == "-" else float(x)


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]


def dist(v):
    return f"median {statistics.median(v):g}, quartiles {q(v, .25):g} – {q(v, .75):g}, max {max(v):g}" if v else "-"


def main():
    A, B = read(sys.argv[1]), read(sys.argv[2])
    progs = sorted(A)
    big = [p for p in progs if int(A[p]["W"]) >= 200]
    print(f"{len(progs)} programs with per-sample work ; {len(big)} with at least 200 weighted operations "
          f"(the lines below are about these)")
    for title, R in (("nodes", A), ("classes kept whole", B)):
        print(f"\n=== {title}")
        print("components :", dist([int(R[p]["comps"]) for p in big]))
        print("largest level of the components (an antichain ; at least 2^width bipartitions) :",
              dist([int(R[p]["width"]) for p in big]))
        print("distinct candidates :", dist([int(R[p]["cands"]) for p in big]),
              "; front :", dist([int(R[p]["front"]) for p in big]))
        unc = [p for p in big if float(R[p]["best_balance"]) < 0.25]
        print(f"no bipartition of balance 0.25 or more : {len(unc)}",
              "(" + ", ".join(f"{p} {float(R[p]['bigcomp']):.2f}" for p in unc[:12]) + ")")
        for b in ("25", "40"):
            ok = [p for p in big if num(R[p]["buf_b" + b]) is not None]
            cut = [num(R[p]["buf_b" + b]) for p in ok]
            order = [num(R[p]["order_b" + b]) for p in ok if num(R[p]["order_b" + b]) is not None]
            rat = [num(R[p]["order_b" + b]) / num(R[p]["buf_b" + b]) for p in ok
                   if num(R[p]["order_b" + b]) is not None and num(R[p]["buf_b" + b]) > 0]
            frac = [num(R[p]["buf_b" + b]) / int(R[p]["values"]) for p in ok if int(R[p]["values"]) > 0]
            print(f"balance >= 0.{b} : {len(ok)} programs ; buffers of the minimum cut : {dist(cut)} ; "
                  f"<= 1 : {sum(1 for x in cut if x <= 1)}, <= 2 : {sum(1 for x in cut if x <= 2)}, "
                  f"<= 8 : {sum(1 for x in cut if x <= 8)}")
            print(f"    cut along an order : {dist(order)} ; order / minimum cut : {dist([round(x, 2) for x in rat])}")
            print(f"    buffers / values read by another component : {dist([round(x, 3) for x in frac])}")
    common = [p for p in big if num(A[p]["buf_b25"]) is not None and num(B[p]["buf_b25"]) is not None]
    inc = [num(B[p]["buf_b25"]) - num(A[p]["buf_b25"]) for p in common]
    lost = [p for p in big if num(A[p]["buf_b25"]) is not None and num(B[p]["buf_b25"]) is None]
    print(f"\nclasses whole against nodes, balance >= 0.25 : {len(common)} programs ; extra buffers {dist(inc)} ; "
          f"same count : {sum(1 for x in inc if x == 0)} ; no longer cuttable : {len(lost)}")
    small = [p for p in big if int(B[p]["comps"]) <= 20]
    print(f"class components <= 20 (exhaustive search possible) : {len(small)} of {len(big)}")


main()
