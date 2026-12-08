import argparse
import glob
import os
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("--blurred", default=os.path.expanduser("~/imgs799/datasets/heldout/psf_only"))
ap.add_argument("--fixed", default=os.path.expanduser("~/imgs799/datasets/heldout_fixed/psf_only"))
ap.add_argument("--out", default=os.path.expanduser("~/imgs799/report/figures/psf_label_shift.png"))
ap.add_argument("--panels", type=int, default=3)
ap.add_argument("--pad", type=int, default=28)
ap.add_argument("--zoom", type=int, default=8)
args = ap.parse_args()


def read_labels(path):
    if not os.path.exists(path):
        return np.zeros((0, 4))
    rows = [list(map(float, l.split()[1:5])) for l in open(path) if l.strip()]
    return np.array(rows).reshape(-1, 4)


def index(root, sub, exts):
    out = {}
    for ext in exts:
        for p in glob.glob(os.path.join(root, sub, "**", "*." + ext), recursive=True):
            out[os.path.splitext(os.path.basename(p))[0]] = p
    return out


fixed_labels = index(args.fixed, "labels", ["txt"])
blurred_labels = index(args.blurred, "labels", ["txt"])
images = index(args.fixed, "images", ["png", "jpg", "jpeg", "tif", "tiff"])

cands = []
for name, fp in fixed_labels.items():
    if name not in blurred_labels or name not in images:
        continue
    f = read_labels(fp)
    b = read_labels(blurred_labels[name])
    if len(b) == 0:
        continue
    for fb in f:
        d = np.hypot(b[:, 0] - fb[0], b[:, 1] - fb[1])
        j = int(np.argmin(d))
        if d[j] < 0.01:
            shrink = 1.0 - (b[j, 2] * b[j, 3]) / (fb[2] * fb[3])
            cands.append((shrink, fb[2] * fb[3], name, fb, b[j]))

cands.sort(key=lambda c: -c[0])
chosen = []
used = set()
for c in cands:
    if c[2] in used or c[1] < 0.0008:
        continue
    used.add(c[2])
    chosen.append(c)
    if len(chosen) == args.panels:
        break

tiles = []
for shrink, area, name, fb, bb in chosen:
    img = Image.open(images[name]).convert("RGB")
    w, h = img.size
    cx, cy = fb[0] * w, fb[1] * h
    x0 = int(max(0, cx - args.pad))
    y0 = int(max(0, cy - args.pad))
    x1 = int(min(w, cx + args.pad))
    y1 = int(min(h, cy + args.pad))
    z = args.zoom
    crop = img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * z, (y1 - y0) * z), Image.NEAREST)
    draw = ImageDraw.Draw(crop)
    for box, color in ((fb, (44, 160, 44)), (bb, (214, 39, 40))):
        bw, bh = box[2] * w, box[3] * h
        l = (box[0] * w - bw / 2 - x0) * z
        t = (box[1] * h - bh / 2 - y0) * z
        draw.rectangle((l, t, l + bw * z, t + bh * z), outline=color, width=3)
    draw.text((6, 6), "area -%d%%" % round(100 * shrink), fill=(255, 255, 255))
    tiles.append(crop)

gap = 8
W = sum(t.size[0] for t in tiles) + gap * (len(tiles) - 1)
H = max(t.size[1] for t in tiles)
canvas = Image.new("RGB", (W, H), (255, 255, 255))
x = 0
for t in tiles:
    canvas.paste(t, (x, 0))
    x += t.size[0] + gap
d = ImageDraw.Draw(canvas)
d.text((6, H - 28), "green: corrected   red: blurred", fill=(255, 255, 255))
os.makedirs(os.path.dirname(args.out), exist_ok=True)
canvas.save(args.out)
print(args.out)
for c in chosen:
    print(c[2], round(c[0], 3))