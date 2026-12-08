import argparse
import json
import os
import re
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--image", required=True)
ap.add_argument("--layout", default="asset_sheet_layout.json")
ap.add_argument("--outdir", default=os.path.expanduser("~/imgs799/report/figures"))
ap.add_argument("--px-per-m", type=float, default=8.0)
ap.add_argument("--row0", type=float, default=540.0)
ap.add_argument("--col0", type=float, default=960.0)
ap.add_argument("--tile", type=int, default=192)
ap.add_argument("--columns", type=int, default=6)
ap.add_argument("--check", default="")
ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
args = ap.parse_args()

img = Image.open(args.image).convert("RGB")
W, H = img.size
layout = json.load(open(args.layout))


def center(p):
    return args.col0 - args.px_per_m * p["y"], args.row0 + args.px_per_m * p["x"]


if args.check:
    chk = img.copy()
    d = ImageDraw.Draw(chk)
    for p in layout:
        cx, cy = center(p)
        r = args.px_per_m * p["cell"] / 2.0
        d.rectangle((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 0), width=2)
        d.line((cx - 6, cy, cx + 6, cy), fill=(255, 0, 0), width=2)
        d.line((cx, cy - 6, cx, cy + 6), fill=(255, 0, 0), width=2)
    chk.save(args.check)
    print(args.check)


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


font = ImageFont.truetype(args.font, 15)
os.makedirs(args.outdir, exist_ok=True)
groups = {}
for p in layout:
    groups.setdefault(coarse(p["model"]), []).append(p)

for group, items in groups.items():
    items.sort(key=lambda p: p["model"])
    cols = min(args.columns, len(items))
    rows_n = (len(items) + cols - 1) // cols
    cell_h = args.tile + 24
    canvas = Image.new("RGB", (cols * (args.tile + 8) - 8, rows_n * cell_h), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    for k, p in enumerate(items):
        cx, cy = center(p)
        half = max(args.px_per_m * p["cell"] / 2.0, 10.0)
        box = (int(round(cx - half)), int(round(cy - half)), int(round(cx + half)), int(round(cy + half)))
        crop = img.crop(box).resize((args.tile, args.tile), Image.LANCZOS)
        tx = (k % cols) * (args.tile + 8)
        ty = (k // cols) * cell_h
        canvas.paste(crop, (tx, ty + 24))
        draw.text((tx, ty + 2), p["model"], fill=(0, 0, 0), font=font)
    out = os.path.join(args.outdir, "assets_sheet_%s.png" % group)
    canvas.save(out)
    print(out, len(items))