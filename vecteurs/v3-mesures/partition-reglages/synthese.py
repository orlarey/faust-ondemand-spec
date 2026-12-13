import csv, math, statistics, sys
def load(f): return {x['prog']:x for x in csv.DictReader(open(f),delimiter='\t')}
names={'A':'d=1, reg full,j,d','B':'d=inf, reg none','C':'d=inf, reg full,j,d','D':'d=1, reg none'}
S={k:load('mesures-%s.tsv'%k) for k in 'ABCD'}
common=sorted(set.intersection(*[set(d) for d in S.values()]))
allk=['w1','w2','w3_4','w5_8','w9_16','w17p']
f=lambda x,k: float(x[k])
gm=lambda xs: math.exp(sum(math.log(x) for x in xs)/len(xs))
print('programmes communs', len(common))
print('reglage\tok\tclasses\tvirtuels\twmean (moy. geo.)\tvoies isolees\tw>=5\tw>=9\tw>=17\tprogrammes identiques a A')
for k in 'ABCD':
    d=S[k]; T=sum(sum(f(d[p],x) for x in allk) for p in common)
    sh=lambda ks: sum(sum(f(d[p],x) for x in ks) for p in common)/T
    same=sum(1 for p in common if d[p]['classes']==S['A'][p]['classes'] and d[p]['wmean']==S['A'][p]['wmean'])
    print('%s (%s)\t%d\t%d\t%d\t%.2f\t%.3f\t%.3f\t%.3f\t%.3f\t%d' % (k, names[k], sum(int(d[p]['ok']) for p in common), sum(int(d[p]['classes']) for p in common), sum(int(d[p]['virtual']) for p in common), gm([f(d[p],'wmean') for p in common]), sh(['w1']), sh(['w5_8','w9_16','w17p']), sh(['w9_16','w17p']), sh(['w17p']), same))
