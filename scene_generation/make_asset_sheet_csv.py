import argparse
import csv
import glob
import json
import os
import re
import statistics
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default=os.path.expanduser("~/imgs799/datasets/dataset_v1_final"))
ap.add_argument("--inventory", default=os.path.expanduser("~/imgs799/v2/inventory.csv"))
ap.add_argument("--csv", default="asset_sheet_objects.csv")
ap.add_argument("--layout", default="asset_sheet_layout.json")
ap.add_argument("--xr", type=float, default=60.0)
ap.add_argument("--yr", type=float, default=110.0)
ap.add_argument("--margin", type=float, default=3.0)
ap.add_argument("--min-cell", type=float, default=7.0)
ap.add_argument("--classes", nargs="*", default=[])
ap.add_argument("--max-z", type=float, default=None)
ap.add_argument("--heights", default="")
ap.add_argument("--air-z", type=float, default=5.0)
args = ap.parse_args()


def coarse(model):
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
    return "other"



heights = np.load(args.heights) if args.heights else None


def water_at(x, y):
    if heights is None:
        return 0.0
    r = int(round(540 + 8 * x))
    c = int(round(960 - 8 * y))
    if r < 7 or c < 7 or r >= heights.shape[0] - 7 or c >= heights.shape[1] - 7:
        return 0.0
    return float(np.percentile(heights[r - 6:r + 7, c - 6:c + 7], 80))


zs = {}
offs = {}
scales = {}
for p in sorted(glob.glob(os.path.join(args.dataset, "scenes", "*_objects.csv"))):
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            if "__" in r["model"]:
                continue
            zs.setdefault(r["model"], []).append(float(r["z"]))
            offs.setdefault(r["model"], []).append(float(r["z"]) - water_at(float(r["x"]), float(r["y"])))
            scales.setdefault(r["model"], []).append(float(r["scale"]))

radii = {}
if os.path.exists(args.inventory):
    with open(args.inventory, newline="") as fh:
        for r in csv.DictReader(fh):
            radii[r["name"]] = 0.5 * max(float(r["x"]), float(r["y"]))

models = sorted(m for m in zs if not args.classes or coarse(m) in args.classes)
items = []
for m in models:
    scale = statistics.median(scales[m])
    size = 2.0 * radii.get(m, 2.0) * scale
    z = statistics.median(zs[m])
    air = z >= args.air_z
    if air:
        z = min(z, args.max_z) if args.max_z is not None else z
    else:
        z = statistics.median(offs[m])
    items.append((m, (air, z), scale, max(args.min_cell, size + args.margin)))

items.sort(key=lambda t: (-t[3], t[0]))

x_lo, x_hi = -args.xr + 2.0, args.xr - 2.0
y_top = args.yr - 2.0
rows = []
shelf_y = y_top
shelf_h = 0.0
cursor = x_lo
placed = []
dropped = []
for m, z, scale, cell in items:
    if cursor + cell > x_hi:
        shelf_y -= shelf_h
        shelf_h = 0.0
        cursor = x_lo
    if shelf_y - cell < -args.yr + 2.0:
        dropped.append(m)
        continue
    cx = cursor + cell / 2.0
    cy = shelf_y - cell / 2.0
    air, zv = z
    zfinal = zv if air else zv + water_at(cx, cy)
    placed.append({"model": m, "x": round(cx, 2), "y": round(cy, 2), "rot": 0.0, "scale": round(scale, 3), "z": round(zfinal, 3), "cell": round(cell, 2)})
    cursor += cell
    shelf_h = max(shelf_h, cell)

with open(args.csv, "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["name", "model", "x", "y", "rot", "scale", "z"])
    for k, p in enumerate(placed):
        wr.writerow(["sheet_%02d" % k, p["model"], p["x"], p["y"], p["rot"], p["scale"], p["z"]])

json.dump(placed, open(args.layout, "w"), indent=1)
print("models", len(models), "placed", len(placed), "dropped", dropped)
print(args.csv, args.layout)