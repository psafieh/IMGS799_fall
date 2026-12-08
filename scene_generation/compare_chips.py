import json
import os
import re
import sys

import numpy as np


def header_for(img_path):
    for cand in (img_path + ".hdr", os.path.splitext(img_path)[0] + ".hdr"):
        if os.path.exists(cand):
            return cand
    sys.exit("no header for " + img_path)


def load(img_path):
    text = open(header_for(img_path)).read()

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
    raw = np.fromfile(img_path, dtype=order + kinds[code])
    if interleave == "bsq":
        cube = raw.reshape(bands, lines, samples)
    elif interleave == "bil":
        cube = raw.reshape(lines, bands, samples).transpose(1, 0, 2)
    else:
        cube = raw.reshape(lines, samples, bands).transpose(2, 0, 1)
    return cube, names


water_prefix = sys.argv[1]
mask_prefix = sys.argv[2]
count = int(sys.argv[3])
keys = [("instance index", "instance"), ("geometry index", "geometry"), ("dominant material", "material")]

for i in range(count):
    wp = "%s%d.img" % (water_prefix, i)
    mp = "%s%d.img" % (mask_prefix, i)
    if not (os.path.exists(wp) and os.path.exists(mp)):
        print("chip", i, "missing", wp, mp)
        continue
    wc, wn = load(wp)
    mc, mn = load(mp)
    print("chip", i)
    for key, label in keys:
        wi = [k for k, n in enumerate(wn) if key in n][0]
        mi = [k for k, n in enumerate(mn) if key in n][0]
        w = np.nan_to_num(wc[wi], nan=-9999.0)
        m = np.nan_to_num(mc[mi], nan=-9999.0)
        mv, mcn = np.unique(m, return_counts=True)
        mbg = mv[np.argmax(mcn)]
        obj = m != mbg
        n_obj = int(obj.sum())
        n_same = int((w[obj] == m[obj]).sum())
        wv, wcn = np.unique(w, return_counts=True)
        wbg = wv[np.argmax(wcn)]
        print("  %-9s mask object px %5d, same value in water render %5d, water background %s" % (label, n_obj, n_same, wbg))
    for k, n in enumerate(mn):
        if "abundance" in n:
            wk = [j for j, nn in enumerate(wn) if nn == n][0]
            ms = float(mc[k].sum())
            ws = float(wc[wk].sum())
            if ms > 0 or ws > 0:
                print("  %-40s mask sum %8.2f  water sum %8.2f" % (n, ms, ws))
    for tag, prefix in (("water", water_prefix), ("mask", mask_prefix)):
        path = "%s%d_meta.json" % (prefix, i)
        if os.path.exists(path):
            polys = json.load(open(path)).get("instance_polygons", {})
            print("  %s polygons: %s" % (tag, {k: len(v) for k, v in polys.items()}))
