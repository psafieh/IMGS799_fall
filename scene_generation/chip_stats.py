import sys

import numpy as np

from hdrio import load

for path in sys.argv[1:]:
    cube, names = load(path)
    rgb = np.stack([cube[[i for i, n in enumerate(names) if n.startswith(c)][0]] for c in ("red", "green", "blue")], axis=-1)
    flat = np.nan_to_num(rgb).reshape(-1, 3).mean(axis=1)
    print(path, "median %.4f p99 %.4f p99.9 %.4f max %.4f" % (np.median(flat), np.percentile(flat, 99), np.percentile(flat, 99.9), flat.max()))