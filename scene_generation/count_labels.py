import re
import sys
import numpy as np

hdr_path = sys.argv[1]
target_index = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
img_path = hdr_path[:-4]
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

raw = np.fromfile(img_path, dtype=order + kinds[code])
if interleave == "bsq":
    cube = raw.reshape(bands, lines, samples)
elif interleave == "bil":
    cube = raw.reshape(lines, bands, samples).transpose(1, 0, 2)
else:
    cube = raw.reshape(lines, samples, bands).transpose(2, 0, 1)

band = [i for i, n in enumerate(names) if "dominant material" in n.lower()][0]
labels = cube[band]
values, counts = np.unique(labels, return_counts=True)
for v, c in zip(values, counts):
    print("index", v, "pixels", c)

rows, cols = np.where(labels == target_index)
if rows.size:
    print("index", target_index, "rows", rows.min(), rows.max(), "cols", cols.min(), cols.max())
