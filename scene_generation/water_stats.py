import sys

import numpy as np

from hdrio import load

for tag in sys.argv[1:]:
    wc, wn = load(tag + "w0.img")
    mc, mn = load(tag + "m0.img")
    rgb = np.nan_to_num(np.stack([wc[[i for i, n in enumerate(wn) if n.startswith(c)][0]] for c in ("red", "green", "blue")], axis=-1))
    inst = np.nan_to_num(mc[[i for i, n in enumerate(mn) if "instance index" in n][0]], nan=-9999.0)
    values, counts = np.unique(inst, return_counts=True)
    water = inst == values[np.argmax(counts)]
    lum = rgb.mean(axis=2)[water]
    med = float(np.median(lum))
    print("%s water pixels %d median %.4f p99 %.4f p99.9 %.4f max %.4f frac_above_3x_median %.5f" % (
        tag, lum.size, med, np.percentile(lum, 99), np.percentile(lum, 99.9), lum.max(), float((lum > 3 * med).mean())))