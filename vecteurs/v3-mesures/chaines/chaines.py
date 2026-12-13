# The potential of the chains : for each setting, the per-sample operation classes, the
# loops left when the chains are fused without sharing (P1) and with recomputation (P2),
# the lanes that are no longer stored, the extra work of P2, and the reads by kind.
# Usage : python3 chaines.py > chaines.tsv   (in this directory)
import csv

SETTINGS = ["A", "d1", "d2", "d3", "d4", "dinf"]


def load(name):
    with open(f"mesures-{name}.tsv") as f:
        return list(csv.DictReader(f, delimiter="\t"))


print("setting\tprograms\tops\tloops_p1\tp1/ops\tops_per_loop_p1\tloops_p2\tp2/ops\tops_per_loop_p2"
      "\tlanes\tlanes_fused_p1\twork_p2/lanes\tperfect\tbroadcast\treduction\tother")
for n in SETTINGS:
    R = load(n)
    assert len(R) == 244 and all(r["ok"] == "1" for r in R), n

    def t(k):
        return sum(int(r[k]) for r in R)

    ops, p1, p2 = t("ch_ops"), t("ch_roots_p1"), t("ch_roots_p2")
    w, f1, w2 = t("ch_work"), t("ch_fused_p1"), t("ch_work_p2")
    print(f"{n}\t{len(R)}\t{ops}\t{p1}\t{p1 / ops:.3f}\t{ops / p1:.2f}\t{p2}\t{p2 / ops:.3f}\t{ops / p2:.2f}"
          f"\t{w}\t{f1 / w:.3f}\t{w2 / w:.3f}\t{t('ch_perfect')}\t{t('ch_bcast')}\t{t('ch_red')}\t{t('ch_other')}")

# against the fusion the tile emitter already does, on the programs it emits at d = 1
# (emetteur-d1.tsv : the vsig-cpp status line of the run of ../compression/)
with open("emetteur-d1.tsv") as f:
    em = {r["prog"]: r for r in csv.DictReader(f, delimiter="\t") if r["arrays"] != "-"}
R = [r for r in load("d1") if r["prog"] in em]
ops = sum(int(r["ch_ops"]) for r in R)
fused = sum(int(em[r["prog"]]["fused"]) for r in R)
p1 = sum(int(r["ch_roots_p1"]) for r in R)
p2 = sum(int(r["ch_roots_p2"]) for r in R)
print(f"# d1, the {len(R)} programs emitted : {ops} operation classes ; the emitter substitutes {fused} arrays,"
      f" leaving about {ops - fused} ; P1 leaves {p1} ({p1 / (ops - fused):.3f}), P2 leaves {p2} ({p2 / (ops - fused):.3f})")
