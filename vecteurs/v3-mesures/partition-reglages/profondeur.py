#!/usr/bin/env python3
"""Width of the classes and regularity of the gathers, by signature depth, without regularization.
Reads mesures-D.tsv (d = 1), mesures-D2/3/4.tsv and mesures-B.tsv (d = inf)."""
import csv, math
def load(f): return {x['prog']: x for x in csv.DictReader(open(f), delimiter='\t')}
runs = [('1', 'mesures-D.tsv'), ('2', 'mesures-D2.tsv'), ('3', 'mesures-D3.tsv'), ('4', 'mesures-D4.tsv'), ('inf', 'mesures-B.tsv')]
S = [(d, load(f)) for d, f in runs]
common = sorted(set.intersection(*[set(m) for _, m in S]))
allk = ['w1', 'w2', 'w3_4', 'w5_8', 'w9_16', 'w17p']
f = lambda x, k: float(x[k])
gm = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs))
print('d\tprogrammes\tok\tclasses\twmean (moy. geo.)\tvoies isolees\tw>=5\tw>=9\tw>=17\trassemblements\tparfaits\tmeles')
for d, m in S:
    T = sum(sum(f(m[p], k) for k in allk) for p in common)
    sh = lambda ks: sum(sum(f(m[p], k) for k in ks) for p in common) / T
    g = sum(int(m[p]['gathers']) for p in common); pf = sum(int(m[p]['perfect']) for p in common)
    print('%s\t%d\t%d\t%d\t%.2f\t%.3f\t%.3f\t%.3f\t%.3f\t%d\t%.3f\t%d' % (d, len(common), sum(int(m[p]['ok']) for p in common),
          sum(int(m[p]['classes']) for p in common), gm([f(m[p], 'wmean') for p in common]), sh(['w1']),
          sh(['w5_8', 'w9_16', 'w17p']), sh(['w9_16', 'w17p']), sh(['w17p']), g, pf / g, sum(int(m[p]['g_mix']) for p in common)))
