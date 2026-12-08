import argparse
import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="/home/ps6253/imgs799/datasets/heldout")
ap.add_argument("--n", type=int, default=3)
ap.add_argument("--win", type=int, default=64)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--out", default="/home/ps6253/imgs799/report/figures/effects_strip.png")
args = ap.parse_args()

conds = [("ctrl", "control"), ("glint_only", "glint only"), ("psf_only", "PSF only"), ("glint_psf", "glint + PSF")]


def read_boxes(path, w, h):
    out = []
    if not os.path.exists(path):
        return out
    for line in open(path):
        p = line.split()
        if len(p) == 5:
            cx, cy, bw, bh = [float(v) for v in p[1:]]
            out.append(((cx - bw / 2) * w, (cy - bh / 2) * h, bw * w, bh * h))
    return out


lab_dir = os.path.join(args.root, "ctrl", "labels", "test")
names = []
for f in sorted(os.listdir(lab_dir)):
    stem = os.path.splitext(f)[0]
    if os.path.getsize(os.path.join(lab_dir, f)) == 0:
        continue
    if all(os.path.exists(os.path.join(args.root, c, "images", "test", stem + ".png")) for c, _ in conds):
        names.append(stem)
random.Random(args.seed).shuffle(names)
picks = names[:args.n]

fig, axes = plt.subplots(len(picks), len(conds), figsize=(2.3 * len(conds), 2.3 * len(picks)), squeeze=False)
for r, stem in enumerate(picks):
    ref = plt.imread(os.path.join(args.root, "ctrl", "images", "test", stem + ".png"))
    h, w = ref.shape[:2]
    bx, by, bw, bh = read_boxes(os.path.join(lab_dir, stem + ".txt"), w, h)[0]
    x0 = int(min(max(bx + bw / 2 - args.win / 2, 0), w - args.win))
    y0 = int(min(max(by + bh / 2 - args.win / 2, 0), h - args.win))
    for c, (cond, title) in enumerate(conds):
        img = plt.imread(os.path.join(args.root, cond, "images", "test", stem + ".png"))
        ax = axes[r][c]
        ax.imshow(img[y0:y0 + args.win, x0:x0 + args.win], interpolation="nearest")
        for (ax0, ay0, aw, ah) in read_boxes(os.path.join(args.root, cond, "labels", "test", stem + ".txt"), w, h):
            if ax0 + aw > x0 and ax0 < x0 + args.win and ay0 + ah > y0 and ay0 < y0 + args.win:
                ax.add_patch(patches.Rectangle((ax0 - x0 - 0.5, ay0 - y0 - 0.5), aw, ah, fill=False, edgecolor="lime", linewidth=1))
        ax.set_xticks([])
        ax.set_yticks([])
        if r == 0:
            ax.set_title(title, fontsize=10)
        if c == 0:
            ax.set_ylabel(stem, fontsize=8)
    print(stem, "crop at", x0, y0)
fig.tight_layout()
fig.savefig(args.out, dpi=200)
print("written", args.out)