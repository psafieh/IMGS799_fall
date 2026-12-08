import numpy as np

from hdrio import load

cube, names = load("b5_water_MX15_EO.img")
picks = [[i for i, n in enumerate(names) if n.startswith(c)][0] for c in ("red", "green", "blue")]
rgb = np.nan_to_num(np.stack([cube[i] for i in picks], axis=-1))
top = rgb.max(axis=2)
tcube, tnames = load("b5_water_MX15_EO_Truth.img")
mat = tcube[[i for i, n in enumerate(tnames) if "dominant material" in n][0]]
order = np.argsort(top.ravel())[::-1][:15]
for k in order:
    r, c = divmod(int(k), top.shape[1])
    print("row %4d col %4d  max %.5f  rgb %s  material %d" % (r, c, top[r, c], np.round(rgb[r, c], 5), int(mat[r, c])))
print("pixels above 0.01:", int((top > 0.01).sum()), " above 0.005:", int((top > 0.005).sum()))
