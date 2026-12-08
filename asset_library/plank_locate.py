import re
import sys
import numpy as np


def load(hdr_path):
    text = open(hdr_path).read()

    def field(name):
        match = re.search(r"^\s*" + name + r"\s*=\s*(.+)$", text, re.M | re.I)
        return match.group(1).strip() if match else None

    samples = int(field("samples"))
    lines = int(field("lines"))
    bands = int(field("bands"))
    code = int(field("data type"))
    interleave = field("interleave").lower()
    order = ">" if int(field("byte order") or 0) == 1 else "<"
    kinds = {1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2", 13: "u4", 14: "i8", 15: "u8"}
    names_text = re.search(r"band names\s*=\s*\{(.*?)\}", text, re.S | re.I).group(1)
    names = [n.strip() for n in names_text.split(",")]
    raw = np.fromfile(hdr_path[:-4], dtype=order + kinds[code])
    if interleave == "bsq":
        cube = raw.reshape(bands, lines, samples)
    elif interleave == "bil":
        cube = raw.reshape(lines, bands, samples).transpose(1, 0, 2)
    else:
        cube = raw.reshape(lines, samples, bands).transpose(2, 0, 1)
    return cube, names


def band(cube, names, key):
    return cube[[i for i, n in enumerate(names) if key in n.lower()][0]]


rad_cube, rad_names = load(sys.argv[1])
tru_cube, tru_names = load(sys.argv[2])
row0, row1, col0, col1 = [int(v) for v in sys.argv[3:7]]

red = band(rad_cube, rad_names, "red")
labels = band(tru_cube, tru_names, "dominant material")
z = band(tru_cube, tru_names, "enu z")
dist = band(tru_cube, tru_names, "distance")

window = red[row0:row1, col0:col1]
threshold = 3.0 * np.median(window)
rows, cols = np.where(window > threshold)
rows = rows + row0
cols = cols + col0

print("bright pixels", rows.size, "threshold", threshold)
for r, c in zip(rows, cols):
    print(r, c, "label", labels[r, c], "z", round(float(z[r, c]), 3), "dist", round(float(dist[r, c]), 2))

values, counts = np.unique(labels[rows, cols], return_counts=True)
for v, n in zip(values, counts):
    print("label", v, "pixels", n)
