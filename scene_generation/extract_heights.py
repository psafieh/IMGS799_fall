import sys

import numpy as np

from hdrio import load

cube, names = load(sys.argv[1])
z = cube[[i for i, n in enumerate(names) if "enu z" in n][0]]
z = np.nan_to_num(z).astype(np.float32)
np.save(sys.argv[2], z)
print("saved", sys.argv[2], z.shape, "min %.3f max %.3f mean %.3f" % (z.min(), z.max(), z.mean()))