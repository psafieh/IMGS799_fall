import argparse
import os
import random
import re

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
ap.add_argument("--dst", required=True)
ap.add_argument("--frac", type=float, required=True)
ap.add_argument("--seed", type=int, default=0)
args = ap.parse_args()


def scene_of(name):
    return int(re.match(r"s(\d+)_", name).group(1))


def listing(split):
    d = os.path.join(args.src, "images", split)
    return sorted(f for f in os.listdir(d) if f.endswith(".png"))


def link(split, files):
    for sub in ("images", "labels"):
        os.makedirs(os.path.join(args.dst, sub, split), exist_ok=True)
    boxes = 0
    for f in files:
        stem = os.path.splitext(f)[0]
        for sub, name in (("images", f), ("labels", stem + ".txt")):
            path = os.path.join(args.dst, sub, split, name)
            if not os.path.lexists(path):
                os.symlink(os.path.join(args.src, sub, split, name), path)
        boxes += sum(1 for line in open(os.path.join(args.src, "labels", split, stem + ".txt")) if line.strip())
    print("%-6s images %4d boxes %4d scenes %3d" % (split, len(files), boxes, len({scene_of(f) for f in files})))


train = listing("train")
scenes = sorted({scene_of(f) for f in train})
keep = set(random.Random(args.seed).sample(scenes, max(1, int(round(args.frac * len(scenes))))))
link("train", [f for f in train if scene_of(f) in keep])
link("val", listing("val"))
link("test", listing("test"))
with open(os.path.join(args.dst, "dataset.yaml"), "w") as fh:
    fh.write("path: %s\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: person\n" % os.path.abspath(args.dst))
print("written", os.path.join(args.dst, "dataset.yaml"))