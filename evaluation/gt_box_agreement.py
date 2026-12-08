import argparse
import csv
from pathlib import Path
import numpy as np
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument("--ref", required=True)
p.add_argument("--test", nargs="+", required=True)
p.add_argument("--names", nargs="+", default=None)
p.add_argument("--min-iou", type=float, default=0.1)
p.add_argument("--exact-iou", type=float, default=0.99)
p.add_argument("--size", type=int, default=0)
p.add_argument("--out", default="")
a = p.parse_args()

def label_files(d):
    d = Path(d)
    root = d / "labels" if (d / "labels").is_dir() else d
    return {f.stem: f for f in sorted(root.rglob("*.txt"))}

def image_size(d, stem):
    base = Path(d)
    img_dir = base / "images" if (base / "images").is_dir() else base
    for f in img_dir.rglob(stem + ".*"):
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
            with Image.open(f) as im:
                return im.size
    return (a.size, a.size) if a.size else None

def read(f):
    rows = []
    for line in f.read_text().splitlines():
        t = line.split()
        if len(t) >= 5:
            rows.append([int(float(t[0]))] + [float(v) for v in t[1:5]])
    return rows

def xyxy(b, w, h):
    cx, cy, bw, bh = b[0] * w, b[1] * h, b[2] * w, b[3] * h
    return cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2

def iou(u, v):
    ix = max(0.0, min(u[2], v[2]) - max(u[0], v[0]))
    iy = max(0.0, min(u[3], v[3]) - max(u[1], v[1]))
    inter = ix * iy
    ua = (u[2] - u[0]) * (u[3] - u[1]) + (v[2] - v[0]) * (v[3] - v[1]) - inter
    return inter / ua if ua > 0 else 0.0

ref_files = label_files(a.ref)
if not ref_files:
    raise SystemExit("no label files found under " + a.ref)
names = a.names or [Path(t).name for t in a.test]
records = []
for tdir, name in zip(a.test, names):
    test_files = label_files(tdir)
    if not test_files:
        raise SystemExit("no label files found under " + tdir)
    n_ref = n_test = 0
    matches = []
    for stem, rf in ref_files.items():
        tf = test_files.get(stem)
        rb = read(rf)
        tb = read(tf) if tf else []
        n_ref += len(rb)
        n_test += len(tb)
        size = image_size(a.ref, rf.stem)
        if size is None:
            raise SystemExit("image size not found for " + rf.stem + "; pass --size")
        w, h = size
        used = set()
        for r in rb:
            ru = xyxy(r, w, h)
            best, bj = 0.0, -1
            for j, t in enumerate(tb):
                if j in used or t[0] != r[0]:
                    continue
                v = iou(ru, xyxy(t, w, h))
                if v > best:
                    best, bj = v, j
            if bj >= 0 and best >= a.min_iou:
                used.add(bj)
                t = tb[bj]
                dx = (t[1] - r[1]) * w
                dy = (t[2] - r[2]) * h
                matches.append((rf.stem, best, float(np.hypot(dx, dy)), t[3] * w / (r[3] * w), t[4] * h / (r[4] * h)))
    ious = np.array([m[1] for m in matches])
    disp = np.array([m[2] for m in matches])
    wr = np.array([m[3] for m in matches])
    hr = np.array([m[4] for m in matches])
    print(name)
    print("  reference boxes", n_ref, "test boxes", n_test, "matched", len(matches))
    print("  IoU mean %.4f median %.4f min %.4f" % (ious.mean(), np.median(ious), ious.min()))
    print("  exact matches (IoU >= %.2f) %d of %d" % (a.exact_iou, int((ious >= a.exact_iou).sum()), len(matches)))
    print("  centre displacement px mean %.3f median %.3f max %.3f" % (disp.mean(), np.median(disp), disp.max()))
    print("  width ratio mean %.4f height ratio mean %.4f" % (wr.mean(), hr.mean()))
    for m in matches:
        records.append((name,) + m)

if a.out:
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["set", "chip", "iou", "centre_disp_px", "width_ratio", "height_ratio"])
        w.writerows(records)