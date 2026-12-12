#!/usr/bin/env python3
"""Hand-made experiment of LES-CLASSES-VECTORIELLES.md on 2dKirchhoffThinPlate.

Reads the scalar code of faust -scal (class ScalDsp) and writes a variant where
some classes of the plate are computed by loops over their 200 lanes, the
stencil staying unrolled. Every operation keeps its operands and its order, so
the outputs stay bit for bit those of the scalar code (with -ffp-contract=off).

  classes.py <scal.h> <out.h> <class name> <level>
  level 1 : the states fRecN[k] become arrays fR<k>[N], the shifts become loops
  level 2 : 1, and the products of the input (fSlow * fTemp1), the own term
            (fConst14 * fRecN[2] + fConst18 * fRecN[1]) and the shared term
            (fConst22 * fRecN[1] - fConst23 * fRecN[2]) are computed by loops
  level 3 : 2, and the 200 products of the output by a loop (the sum tree stays)
  level 4 : 3, and the output sum by a loop (another order : not bit for bit)
"""
import re, sys

src, dst, cls, level = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
s = open(src).read()
s = s.replace('ScalDsp', cls)
real = re.search(r'\n\t(float|double) fRec0\[3\];', s).group(1)
n = len(re.findall(r'\n\t' + real + r' fRec\d+\[3\];', s))
assert n == 200, n

head, rest = s.split('\t\tfor (int i0 = 0; i0 < count; i0 = i0 + 1) {\n', 1)
body, tail = rest.split('\n\t\t}\n\t}\n', 1)
lines = body.split('\n')

# the shifts fRecN[2] = fRecN[1]; fRecN[1] = fRecN[0]; become two loops
shift = re.compile(r'^\s*fRec(\d+)\[([12])\] = fRec\1\[([01])\];$')
kept = [l for l in lines if not shift.match(l)]
assert len(lines) - len(kept) == 2 * n, len(lines) - len(kept)
lines = kept

pre, decl = [], []
if level >= 2:
    win = {}
    def p_sub(m):
        j = int(m.group(2)); win[j] = m.group(1)
        return 'fP[%d]' % j
    lines2 = []
    for l in lines:
        m = re.match(r'^\s*fRec(\d+)\[0\] = ', l)
        if m:
            j = int(m.group(1))
            l, k = re.subn(r'(fSlow\d+) \* fTemp1\b', lambda mm: (win.__setitem__(j, mm.group(1)) or 'fP[%d]' % j), l)
            assert k == 1, l
            l, k = re.subn(r'\(fConst14 \* fRec%d\[2\] \+ fConst18 \* fRec%d\[1\]\)' % (j, j), 'fS[%d]' % j, l)
            assert k == 1, l
        # the shared term, only where it is a whole operand ("= X ;", "= X + ..." or "(X)")
        l = re.sub(r'= fConst22 \* fRec(\d+)\[1\] - fConst23 \* fRec\1\[2\](?=;| \+ )', lambda mm: '= fT[%s]' % mm.group(1), l)
        l = re.sub(r'\(fConst22 \* fRec(\d+)\[1\] - fConst23 \* fRec\1\[2\]\)', lambda mm: 'fT[%s]' % mm.group(1), l)
        lines2.append(l)
    lines = lines2
    assert len(win) == n
    assert sum(l.count('fT[') for l in lines) == n, sum(l.count('fT[') for l in lines)
    decl.append('\t\t%s fWin[%d];' % (real, n))
    decl += ['\t\tfWin[%d] = %s;' % (j, win[j]) for j in range(n)]
    # the products of the input, once fTemp1 is known
    t1 = [i for i, l in enumerate(lines) if re.match(r'^\s*' + real + r' fTemp1 = ', l)]
    assert len(t1) == 1
    lines.insert(t1[0] + 1, '\t\t\tfor (int j = 0; j < %d; j++) fP[j] = fWin[j] * fTemp1;' % n)
    pre += ['\t\t\tfor (int j = 0; j < %d; j++) fS[j] = fConst14 * fR2[j] + fConst18 * fR1[j];' % n,
            '\t\t\tfor (int j = 0; j < %d; j++) fT[j] = fConst22 * fR1[j] - fConst23 * fR2[j];' % n]

out = [i for i, l in enumerate(lines) if 'output0[i0] =' in l]
assert len(out) == 1
oi = out[0]
if level >= 3:
    wout = {}
    def q_sub(m):
        wout[int(m.group(2))] = m.group(1)
        return 'fQ[%s]' % m.group(2)
    lines[oi], k = re.subn(r'(fSlow\d+) \* fRec(\d+)\[0\]', q_sub, lines[oi])
    assert k == n and len(wout) == n, k
    decl.append('\t\t%s fWout[%d];' % (real, n))
    decl += ['\t\tfWout[%d] = %s;' % (j, wout[j]) for j in range(n)]
    qloop = '\t\t\tfor (int j = 0; j < %d; j++) fQ[j] = fWout[j] * fR0[j];' % n
    if level >= 4:
        lines[oi] = ('\t\t\t{ %s acc = %s(0); for (int j = 0; j < %d; j++) acc += fWout[j] * fR0[j];'
                     ' output0[i0] = static_cast<FAUSTFLOAT>(acc); }') % (real, real, n)
    else:
        lines.insert(oi, qloop)

# the states as arrays : fRecN[k] -> fR<k>[N]
body = '\n'.join(pre + lines)
body = re.sub(r'fRec(\d+)\[([012])\]', lambda m: 'fR%s[%s]' % (m.group(2), m.group(1)), body)
body += '\n\t\t\tfor (int j = 0; j < %d; j++) fR2[j] = fR1[j];' % n
body += '\n\t\t\tfor (int j = 0; j < %d; j++) fR1[j] = fR0[j];' % n

# members : the arrays of states and of the loops ; instanceClear sets the states to 0
members = '\t%s fR0[%d], fR1[%d], fR2[%d];\n' % (real, n, n, n)
if level >= 2: members += '\t%s fP[%d], fS[%d], fT[%d];\n' % (real, n, n, n)
if level >= 3: members += '\t%s fQ[%d];\n' % (real, n)
head = head.replace('\n\t' + real + ' fRec0[3];', '\n' + members + '\t' + real + ' fRec0[3];', 1)
head = head.replace('\tvirtual void instanceClear() {\n',
                    '\tvirtual void instanceClear() {\n\t\tfor (int j = 0; j < %d; j++) { fR0[j] = 0; fR1[j] = 0; fR2[j] = 0; }\n' % n, 1)
assert 'fR0[j] = 0' in head
head = head.rstrip('\n') + '\n' + '\n'.join(decl) + '\n'
open(dst, 'w').write(head + '\t\tfor (int i0 = 0; i0 < count; i0 = i0 + 1) {\n' + body + '\n\t\t}\n\t}\n' + tail)
