import sys

import numpy as np

from hdrio import load

cube, names = load(sys.argv[1])
heights = np.load(sys.argv[2])


def band(key):
    return cube[[i for i, n in enumerate(names) if key in n][0]]


x, y, z = band("enu x"), band("enu y"), band("enu z")
inst = np.nan_to_num(band("instance index"), nan=-9999.0)
values, counts = np.unique(inst, return_counts=True)
sel = (inst == values[np.argmax(counts)]) & np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
r = np.rint(540 + 8 * x[sel]).astype(int)
c = np.rint(960 - 8 * y[sel]).astype(int)
ok = (r >= 0) & (r < heights.shape[0]) & (c >= 0) & (c < heights.shape[1])
d = np.abs(z[sel][ok] - heights[r[ok], c[ok]])
print("water pixels compared: %d of %d" % (int(ok.sum()), int(sel.sum())))
print("abs diff: mean %.3f  median %.3f  p95 %.3f m" % (d.mean(), np.median(d), np.percentile(d, 95)))