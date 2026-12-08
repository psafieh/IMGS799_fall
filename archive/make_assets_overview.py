import argparse
import csv
import glob
import json
import os
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default=os.path.expanduser("~/imgs799/datasets/dataset_v1_final"))
ap.add_argument("--out", default=os.path.expanduser("~/imgs799/report/figures/assets_overview.png"))
ap.add_argument("--per-class", type=int, default=3)
ap.add_argument("--window", type=int, default=64)
ap.add_argument("--zoom", type=int, default=3)
ap.add_argument("--search", type=int, default=56)
ap.add_argument("--threshold", type=int, default=45)
ap.add_argument("--min-pixels", type=int, default=6)
ap.add_argument("--groups-per-row", type=int, default=2)
ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
args = ap.parse_args()

GENERIC = {"survivor", "debris", "wildlife", "vessel", "boat", "mat", "bird", "seaweed", "zodiac", "vest"}
ORDER = ["person", "flotation", "raft", "boat", "debris", "rock", "wildlife", "buoy"]


def coarse(name):
    n = name.lower()
    if n == "person":
        return "person"
    if n in ("flotation", "lifejacket"):
        return "flotation"
    if n.startswith("raft"):
        return "raft"
    if n.startswith("rock"):
        return "rock"
    if n.startswith("buoy"):
        return "buoy"
    if n.startswith(("bird", "eagle", "goose", "seagull", "otter", "seal", "seaweed")):
        return "wildlife"
    if n.startswith(("motorboat", "rescue", "dinghy", "vessel", "catamaran", "sailboat", "sport_trimaran", "trimaran")):
        return "boat"
    if n.startswith(("barrel", "crate", "debris", "driftwood", "pallet", "plank", "trash")):
        return "debris"
    return None


def parse_target(log_row):
    fields = next(csv.reader([log_row]))
    parts = fields[-1].split(":")
    if len(parts) < 2:
        return None, None
    return parts[0], parts[-1]


def find_image(root, chip):
    for split in ("train", "val", "test"):
        for ext in ("png", "jpg", "tif"):
            p = os.path.join(root, "images", split, chip + "." + ext)
            if os.path.exists(p):
                return p
    return None


def locate(arr, hint):
    h, w = arr.shape[:2]
    if hint is not None:
        return hint
    med = np.median(arr.reshape(-1, 3), axis=0)
    dev = np.abs(arr.astype(int) - med).sum(axis=2)
    yy, xx = np.mgrid[0:h, 0:w]
    near = (np.hypot(xx - w / 2.0, yy - h / 2.0) <= args.search) & (dev > args.threshold)
    if near.sum() < args.min_pixels:
        return None
    return float(np.median(xx[near])), float(np.median(yy[near]))


by_class = {}
for mp in sorted(glob.glob(os.path.join(args.dataset, "meta", "*.json"))):
    meta = json.load(open(mp))
    first, last = parse_target(meta.get("log_row", ""))
    if not last:
        continue
    group = coarse(last)
    if group is None:
        continue
    hint = None
    label = last if first in GENERIC else first
    if group == "person":
        if first in GENERIC:
            continue
        boxes = [o["box"] for o in meta.get("objects", []) if o.get("labeled")]
        if not boxes:
            continue
        b = boxes[0]
        hint = ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)
        label = first
    by_class.setdefault(group, []).append((zlib.crc32(meta["chip"].encode()), meta["chip"], label, hint))

print({k: len(v) for k, v in by_class.items()})

picked = {}
for group, items in by_class.items():
    items.sort()
    seen = set()
    chosen = []
    for key, chip, label, hint in items:
        if label in seen:
            continue
        path = find_image(args.dataset, chip)
        if path is None:
            continue
        arr = np.array(Image.open(path).convert("RGB"))
        pos = locate(arr, hint)
        if pos is None:
            continue
        seen.add(label)
        chosen.append((chip, label, pos, path))
        if len(chosen) == args.per_class:
            break
    picked[group] = chosen

font = ImageFont.truetype(args.font, 15)
fontb = ImageFont.truetype(args.font, 19)
tile = args.window * args.zoom
head = 46
gap = 8
group_w = tile * args.per_class + gap * (args.per_class - 1)
classes = [c for c in ORDER if c in picked]
rows = (len(classes) + args.groups_per_row - 1) // args.groups_per_row
W = args.groups_per_row * group_w + 28 * (args.groups_per_row - 1)
H = rows * (tile + head + 14)
canvas = Image.new("RGB", (W, H), (255, 255, 255))
draw = ImageDraw.Draw(canvas)

for gi, group in enumerate(classes):
    gx = (gi % args.groups_per_row) * (group_w + 28)
    gy = (gi // args.groups_per_row) * (tile + head + 14)
    draw.text((gx, gy), group, fill=(0, 0, 0), font=fontb)
    for ti, (chip, label, pos, path) in enumerate(picked[group]):
        img = Image.open(path).convert("RGB")
        w, h = img.size
        half = args.window // 2
        x0 = int(round(min(max(pos[0] - half, 0), w - args.window)))
        y0 = int(round(min(max(pos[1] - half, 0), h - args.window)))
        crop = img.crop((x0, y0, x0 + args.window, y0 + args.window)).resize((tile, tile), Image.LANCZOS)
        tx = gx + ti * (tile + gap)
        canvas.paste(crop, (tx, gy + head))
        draw.text((tx, gy + 24), label, fill=(60, 60, 60), font=font)

os.makedirs(os.path.dirname(args.out), exist_ok=True)
canvas.save(args.out)
print(args.out)
for group in classes:
    print(group, [(c[0], c[1]) for c in picked[group]])