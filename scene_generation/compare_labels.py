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
    names = [n.strip().lower() for n in names_text.split(",")]
    raw = np.fromfile(hdr_path[:-4], dtype=order + kinds[code])
    if interleave == "bsq":
        cube = raw.reshape(bands, lines, samples)
    elif interleave == "bil":
        cube = raw.reshape(lines, bands, samples).transpose(1, 0, 2)
    else:
        cube = raw.reshape(lines, samples, bands).transpose(2, 0, 1)
    labels = cube[[i for i, n in enumerate(names) if "dominant material" in n][0]]
    z = cube[[i for i, n in enumerate(names) if "enu z" in n][0]]
    return labels, z


mask_labels, mask_z = load(sys.argv[1])
water_labels, water_z = load(sys.argv[2])
target = float(sys.argv[3])

sel = mask_labels == target
print("pixels labeled", target, "in the water-free pass:", int(sel.sum()))
values, counts = np.unique(water_labels[sel], return_counts=True)
for v, c in zip(values, counts):
    print("  water render calls them label", v, ":", int(c))

if len(sys.argv) > 4:
    ref_labels, ref_z = load(sys.argv[4])
    both = (water_labels == 1) & (ref_labels == 1)
    diff = np.abs(water_z - ref_z)[both]
    print("water pixels compared against the reference render:", int(both.sum()))
    print("max |dz|:", float(diff.max()), "mean |dz|:", float(diff.mean()))
    print("fraction with |dz| < 1e-6:", float((diff < 1e-6).mean()))

print()
for t in range(3, 15):
    sel = mask_labels == t
    n = int(sel.sum())
    hit = int((water_labels[sel] == t).sum())
    buried = sel & (water_labels == 1)
    zb = water_z[buried]
    line = "label %d: %d in mask, %d seen in water render" % (t, n, hit)
    if zb.size:
        line += ", buried pixels water z min %.3f mean %.3f max %.3f" % (zb.min(), zb.mean(), zb.max())
    print(line)
