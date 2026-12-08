import argparse
import numpy as np
from PIL import Image
from hdrio import load

ap = argparse.ArgumentParser()
ap.add_argument("hdr")
ap.add_argument("out")
ap.add_argument("--white", type=float, default=0.35)
ap.add_argument("--gamma", type=float, default=2.2)
args = ap.parse_args()

path = args.hdr[:-4] if args.hdr.endswith(".hdr") else args.hdr
if not path.endswith(".img"):
    path = path + ".img"
cube, names = load(path)
bands = []
for c in ("red", "green", "blue"):
    idx = [i for i, n in enumerate(names) if n.lower().startswith(c)]
    bands.append(cube[idx[0]])
rgb = np.nan_to_num(np.stack(bands, axis=-1))
rgb8 = (255.0 * np.clip(rgb / args.white, 0, 1) ** (1.0 / args.gamma)).astype(np.uint8)
Image.fromarray(rgb8).save(args.out)
print(args.out, rgb8.shape)