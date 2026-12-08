import json
import sys

import numpy as np

from hdrio import load

prefix = sys.argv[1]
idx = int(sys.argv[2])
cube, names = load("%s%d.img" % (prefix, idx))
for key in ("instance index", "geometry index", "dominant material"):
    band = cube[[i for i, n in enumerate(names) if key in n][0]]
    values, counts = np.unique(np.nan_to_num(band, nan=-9999.0), return_counts=True)
    top = np.argsort(counts)[::-1][:12]
    print(key, [(float(values[k]), int(counts[k])) for k in top])
meta = json.load(open("%s%d_meta.json" % (prefix, idx)))
for name, poly in meta.get("instance_polygons", {}).items():
    arr = np.array(poly, dtype=float)
    print("polygon", name, "vertices", len(arr), "x", arr[:, 0].min(), arr[:, 0].max(), "y", arr[:, 1].min(), arr[:, 1].max())
print("meta keys:", sorted(meta))
