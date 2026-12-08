import re
import sys
import numpy as np

hdr_path = sys.argv[1]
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

r0, r1, c0, c1 = 526, 554, 940, 980
lab = labels[r0:r1, c0:c1]
zz = z[r0:r1, c0:c1]
water = zz[lab == 1]
box = zz[lab == 3]
print("water near box: min", water.min(), "mean", water.mean(), "max", water.max())
print("box pixels:", box.size, "z min", box.min(), "max", box.max())
