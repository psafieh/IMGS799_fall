import argparse
import csv
import json
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np

ORDER = ["orange", "a", "b", "c", "d", "e", "f", "g", "h"]


def parse():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
    ap.add_argument("--out", default="/home/ps6253/imgs799/report/figures/appearance_profiles.png")
    ap.add_argument("--table", default="/home/ps6253/imgs799/report/tables/appearance_profiles_chips.csv")
    ap.add_argument("--first", type=int, default=100)
    ap.add_argument("--min_vis", type=float, default=0.9)
    ap.add_argument("--min_px", type=int, default=30)
    ap.add_argument("--win", type=int, default=40)
    ap.add_argument("--zoom", type=int, default=6)
    return ap.parse_args()


def profile_of(model):
    m = re.search(r"__([a-h])$", model)
    return m.group(1) if m else "orange"


def single_person_scenes(root, first):
    out = {}
    for row in csv.DictReader(open(os.path.join(root, "stats.csv"))):
        sid = row["scene"]
        if int(sid[1:]) < first or int(row["persons"]) != 1:
            continue
        path = os.path.join(root, "scenes", sid + "_objects.csv")
        if not os.path.exists(path):
            continue
        people = [r for r in csv.DictReader(open(path)) if r["name"].startswith("person")]
        if len(people) == 1:
            out[sid] = profile_of(people[0]["model"])
    return out


def candidates(root, sid, args):
    found = []
    meta_dir = os.path.join(root, "meta")
    for name in sorted(os.listdir(meta_dir)):
        if not name.startswith(sid + "_p"):
            continue
        meta = json.load(open(os.path.join(meta_dir, name)))
        people = [o for o in meta["objects"] if o["class"] == "person" and o["labeled"]]
        if len(people) != 1:
            continue
        o = people[0]
        if o["visible_fraction"] < args.min_vis or o["mask_px"] < args.min_px:
            continue
        found.append((meta["chip"], meta["split"], o))
    return found


def crop(root, chip, split, box, win):
    img = mpimg.imread(os.path.join(root, "images", split, chip + ".png"))
    h, w = img.shape[:2]
    cx = (box[0] + box[2]) // 2
    cy = (box[1] + box[3]) // 2
    x0 = int(np.clip(cx - win // 2, 0, w - win))
    y0 = int(np.clip(cy - win // 2, 0, h - win))
    return img[y0:y0 + win, x0:x0 + win, :3]


def main():
    args = parse()
    scenes = single_person_scenes(args.root, args.first)
    chosen = {}
    for sid in sorted(scenes):
        prof = scenes[sid]
        if prof in chosen:
            continue
        found = candidates(args.root, sid, args)
        if found:
            chip, split, o = found[0]
            chosen[prof] = (sid, chip, split, o)
    missing = [p for p in ORDER if p not in chosen]
    if missing:
        print("no qualifying chip for profiles:", missing)
    fig, axes = plt.subplots(3, 3, figsize=(5.2, 5.4))
    for ax, prof in zip(axes.flat, ORDER):
        ax.set_xticks([])
        ax.set_yticks([])
        if prof not in chosen:
            ax.set_title(prof, fontsize=9)
            continue
        sid, chip, split, o = chosen[prof]
        tile = crop(args.root, chip, split, o["box"], args.win)
        tile = np.repeat(np.repeat(tile, args.zoom, axis=0), args.zoom, axis=1)
        ax.imshow(tile)
        ax.set_title("Orange (original)" if prof == "orange" else "Profile " + prof, fontsize=9)
    fig.tight_layout()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    fig.savefig(args.out, dpi=300)
    os.makedirs(os.path.dirname(args.table), exist_ok=True)
    with open(args.table, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["profile", "scene", "chip", "split", "mask_px", "visible_fraction"])
        for prof in ORDER:
            if prof in chosen:
                sid, chip, split, o = chosen[prof]
                wr.writerow([prof, sid, chip, split, o["mask_px"], o["visible_fraction"]])
    print("wrote", args.out)
    print("wrote", args.table)


main()