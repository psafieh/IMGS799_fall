import argparse
import os
import random
import re

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
ap.add_argument("--dst", required=True)
ap.add_argument("--mode", choices=["orange", "varied"], required=True)
ap.add_argument("--cut", type=int, default=180)
ap.add_argument("--seed", type=int, default=0)
args = ap.parse_args()


def scene_of(name):
    return int(re.match(r"s(\d+)_", name).group(1))


def listing(split):
    d = os.path.join(args.src, "images", split)
    return sorted(f for f in os.listdir(d) if f.endswith(".png"))


def pick(files, n, rng):
    scenes = sorted({scene_of(f) for f in files})
    keep = set(rng.sample(scenes, min(n, len(scenes))))
    return [f for f in files if scene_of(f) in keep]


def link(dst_split, src_split, files):
    for sub in ("images", "labels"):
        os.makedirs(os.path.join(args.dst, sub, dst_split), exist_ok=True)
    boxes = 0
    for f in files:
        stem = os.path.splitext(f)[0]
        for sub, name in (("images", f), ("labels", stem + ".txt")):
            target = os.path.join(args.src, sub, src_split, name)
            path = os.path.join(args.dst, sub, dst_split, name)
            if not os.path.lexists(path):
                os.symlink(target, path)
        boxes += sum(1 for line in open(os.path.join(args.src, "labels", src_split, stem + ".txt")) if line.strip())
    print("%-6s images %4d boxes %4d scenes %3d" % (dst_split, len(files), boxes, len({scene_of(f) for f in files})))


rng = random.Random(args.seed)
train_all, val_all, test_all = listing("train"), listing("val"), listing("test")
orange_train = [f for f in train_all if scene_of(f) < args.cut]
orange_val = [f for f in val_all if scene_of(f) < args.cut]
if args.mode == "orange":
    train, val = orange_train, orange_val
else:
    n_train = len({scene_of(f) for f in orange_train})
    n_val = len({scene_of(f) for f in orange_val})
    train = pick([f for f in train_all if scene_of(f) >= args.cut], n_train, rng)
    val = pick([f for f in val_all if scene_of(f) >= args.cut], n_val, rng)
test = [f for f in test_all if scene_of(f) >= args.cut]
link("train", "train", train)
link("val", "val", val)
link("test", "test", test)
with open(os.path.join(args.dst, "dataset.yaml"), "w") as fh:
    fh.write("path: %s\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: person\n" % os.path.abspath(args.dst))
print("written", os.path.join(args.dst, "dataset.yaml"))