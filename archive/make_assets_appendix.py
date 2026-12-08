import argparse
import csv
import glob
import json
import math
import os
import re
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default=os.path.expanduser("~/imgs799/datasets/dataset_v1_final"))
ap.add_argument("--outdir", default=os.path.expanduser("~/imgs799/report/figures"))
ap.add_argument("--columns", type=int, default=6)
ap.add_argument("--tile", type=int, default=192)
ap.add_argument("--search", type=int, default=70)
ap.add_argument("--facet-min", type=int, default=40)
ap.add_argument("--facet-max", type=int, default=400)
ap.add_argument("--white", type=int, default=170)
ap.add_argument("--pick", nargs="*", default=[])
ap.add_argument("--threshold", type=int, default=45)
ap.add_argument("--min-pixels", type=int, default=4)
ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
args = ap.parse_args()

WINDOW = {"person": 64, "flotation": 64, "raft": 96, "boat": 176, "debris": 80, "rock": 80, "wildlife": 80, "buoy": 64, "other": 96}
ORDER = ["person", "flotation", "raft", "boat", "debris", "rock", "wildlife", "buoy", "other"]


def coarse(model, name):
    n = model.lower()
    if re.match(r"^h\d\d_", n):
        return "person"
    if n.startswith(("lifering", "lifejacket", "vest", "flotation")):
        return "flotation"
    if n.startswith("raft"):
        return "raft"
    if n.startswith("rock"):
        return "rock"
    if n.startswith("buoy"):
        return "buoy"
    if n.startswith(("bird", "eagle", "goose", "seagull", "otter", "seal", "seaweed")):
        return "wildlife"
    if n.startswith(("motorboat", "rescue", "dinghy", "vessel", "catamaran", "sailboat", "sport_trimaran", "trimaran", "zodiac")):
        return "boat"
    if n.startswith(("barrel", "crate", "debris", "driftwood", "pallet", "plank", "trash")):
        return "debris"
    prefix = name.split("_")[0].lower()
    if prefix in WINDOW:
        return prefix
    return "other"


objects = {}
for p in sorted(glob.glob(os.path.join(args.dataset, "scenes", "*_objects.csv"))):
    scene = os.path.basename(p).split("_")[0]
    rows = []
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            rows.append((r["name"], r["model"], float(r["x"]), float(r["y"])))
    objects[scene] = rows

chips_at = {}
for p in sorted(glob.glob(os.path.join(args.dataset, "meta", "*.json"))):
    meta = json.load(open(p))
    try:
        fields = next(csv.reader([meta["log_row"]]))
        x, y = float(fields[2]), float(fields[3])
    except (KeyError, ValueError, IndexError):
        continue
    chips_at.setdefault((meta["scene"], round(x, 2), round(y, 2)), []).append(meta["chip"])


def find_image(chip):
    for split in ("train", "val", "test"):
        for ext in ("png", "jpg", "tif"):
            q = os.path.join(args.dataset, "images", split, chip + "." + ext)
            if os.path.exists(q):
                return q
    return None


candidates = {}
for scene, rows in objects.items():
    for i, (name, model, x, y) in enumerate(rows):
        if "__" in model:
            continue
        chips = chips_at.get((scene, round(x, 2), round(y, 2)))
        if not chips:
            continue
        nn = min([math.hypot(x - o[2], y - o[3]) for j, o in enumerate(rows) if j != i] or [1e9])
        for chip in chips:
            candidates.setdefault(model, []).append((-nn, zlib.crc32(chip.encode()), chip, name))


def components(mask):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    out = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                stack = [(y, x)]
                seen[y, x] = True
                pts = []
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True
                                stack.append((ny, nx))
                out.append(np.array(pts))
    return out


def is_facet(arr, pts):
    area = len(pts)
    if area < args.facet_min or area > args.facet_max:
        return False
    ys, xs = pts[:, 0], pts[:, 1]
    bh, bw = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    if not 0.55 < bw / float(bh) < 1.8:
        return False
    white = (arr[ys, xs].min(axis=1) >= args.white).mean()
    return white > 0.5


def locate(arr, model):
    h, w = arr.shape[:2]
    med = np.median(arr.reshape(-1, 3), axis=0)
    dev = np.abs(arr.astype(int) - med).sum(axis=2)
    comps = [c for c in components(dev > args.threshold) if len(c) >= args.min_pixels and not is_facet(arr, c)]
    near = []
    for c in comps:
        cy, cx = c[:, 0].mean(), c[:, 1].mean()
        d = math.hypot(cx - w / 2.0, cy - h / 2.0)
        if d <= args.search:
            near.append((d, cx, cy, c))
    if not near:
        return None
    if "patch" in model:
        pts = np.concatenate([n[3] for n in near])
        return float(np.median(pts[:, 1])), float(np.median(pts[:, 0]))
    near.sort(key=lambda n: n[0])
    return near[0][1], near[0][2]


forced = dict(x.split('=') for x in args.pick)
chosen = {}
for model, items in candidates.items():
    if model in forced:
        items = [it for it in items if it[2] == forced[model]]
    items.sort()
    for negnn, key, chip, name in items:
        path = find_image(chip)
        if path is None:
            continue
        pos = locate(np.array(Image.open(path).convert("RGB")), model)
        if pos is None:
            continue
        chosen[model] = (coarse(model, name), chip, path, pos, -negnn)
        break

print("models with candidates", len(candidates), "with tiles", len(chosen))
missing = sorted(set(candidates) - set(chosen))
print("no usable tile", missing)

font = ImageFont.truetype(args.font, 15)
fontb = ImageFont.truetype(args.font, 19)
os.makedirs(args.outdir, exist_ok=True)

for group in ORDER:
    models = sorted(m for m, v in chosen.items() if v[0] == group)
    if not models:
        continue
    cols = min(args.columns, len(models))
    rows_n = (len(models) + cols - 1) // cols
    cell_h = args.tile + 24
    canvas = Image.new("RGB", (cols * (args.tile + 8) - 8, rows_n * cell_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    for k, model in enumerate(models):
        g, chip, path, pos, nn = chosen[model]
        img = Image.open(path).convert("RGB")
        w, h = img.size
        win = WINDOW[group]
        x0 = int(round(min(max(pos[0] - win / 2.0, 0), w - win)))
        y0 = int(round(min(max(pos[1] - win / 2.0, 0), h - win)))
        crop = img.crop((x0, y0, x0 + win, y0 + win)).resize((args.tile, args.tile), Image.LANCZOS)
        cx = (k % cols) * (args.tile + 8)
        cy = (k // cols) * cell_h
        canvas.paste(crop, (cx, cy + 24))
        draw.text((cx, cy + 2), model, fill=(0, 0, 0), font=font)
    out = os.path.join(args.outdir, "assets_appendix_%s.png" % group)
    canvas.save(out)
    print(out, len(models), "window", WINDOW[group], "px")
    print("  ", ", ".join("%s(%s,%.0fm)" % (m, chosen[m][1], chosen[m][4]) for m in models))