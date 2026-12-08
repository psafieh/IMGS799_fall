import re

import numpy as np

KINDS = {1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2", 13: "u4", 14: "i8", 15: "u8"}


def load(img_path):
    text = open(img_path + ".hdr").read()

    def field(name):
        match = re.search(r"^\s*" + name + r"\s*=\s*(.+)$", text, re.M | re.I)
        return match.group(1).strip() if match else None

    samples = int(field("samples"))
    lines = int(field("lines"))
    bands = int(field("bands"))
    code = int(field("data type"))
    interleave = field("interleave").lower()
    order = ">" if int(field("byte order") or 0) == 1 else "<"
    names_text = re.search(r"band names\s*=\s*\{(.*?)\}", text, re.S | re.I).group(1)
    names = [n.strip().lower() for n in names_text.split(",")]
    raw = np.fromfile(img_path, dtype=order + KINDS[code])
    if interleave == "bsq":
        cube = raw.reshape(bands, lines, samples)
    elif interleave == "bil":
        cube = raw.reshape(lines, bands, samples).transpose(1, 0, 2)
    else:
        cube = raw.reshape(lines, samples, bands).transpose(2, 0, 1)
    return cube, names
