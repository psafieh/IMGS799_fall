import sys

import numpy as np

from hdrio import load

prefix, idx, label = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
cube, names = load("%s%d.img" % (prefix, idx))


def band(key):
    return cube[[i for i, n in enumerate(names) if key in n][0]]


mat = band("dominant material")
rows, cols = np.where(mat == label)
print("pixels with material", label, ":", rows.size)
rgb = {}
for c in ("red", "green", "blue"):
    rgb[c] = cube[[i for i, n in enumerate(names) if n.startswith(c)][0]]
print("median rgb", {c: float(np.median(rgb[c])) for c in rgb})
z = band("enu z")
inst = band("instance index")
for r, c in zip(rows[:30], cols[:30]):
    print(r, c, "z", round(float(z[r, c]), 3), "instance", float(inst[r, c]), "rgb", [round(float(rgb[k][r, c]), 6) for k in ("red", "green", "blue")])
