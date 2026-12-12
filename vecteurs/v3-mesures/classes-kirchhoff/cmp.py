#!/usr/bin/env python3
"""cmp.py <ref> <file> : largest difference relative to the peak of the reference, and the number of samples that differ."""
import struct, sys
a = open(sys.argv[1], 'rb').read(); b = open(sys.argv[2], 'rb').read()
assert len(a) == len(b) and len(a) > 0, (len(a), len(b))
x = struct.unpack('%dd' % (len(a) // 8), a); y = struct.unpack('%dd' % (len(b) // 8), b)
peak = max(abs(v) for v in x)
diff = [abs(u - v) for u, v in zip(x, y)]
print('peak %.3g  max rel %.3g  samples differing %d / %d' % (peak, max(diff) / peak, sum(1 for d in diff if d != 0), len(x)))
