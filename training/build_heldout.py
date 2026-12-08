import argparse
import glob
import os

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--dst", required=True)
args = ap.parse_args()
for sub in ("images", "labels"):
    os.makedirs(os.path.join(args.dst, sub, "test"), exist_ok=True)
n = 0
boxes = 0
for split in ("train", "val", "test"):
    for path in sorted(glob.glob(os.path.join(args.src, "images", split, "*.png"))):
        stem = os.path.splitext(os.path.basename(path))[0]
        lab = os.path.join(args.src, "labels", split, stem + ".txt")
        for src_path, kind, name in ((path, "images", stem + ".png"), (lab, "labels", stem + ".txt")):
            dst_path = os.path.join(args.dst, kind, "test", name)
            if not os.path.lexists(dst_path):
                os.symlink(src_path, dst_path)
        n += 1
        boxes += sum(1 for line in open(lab) if line.strip())
with open(os.path.join(args.dst, "dataset.yaml"), "w") as fh:
    fh.write("path: %s\ntrain: images/test\nval: images/test\ntest: images/test\nnames:\n  0: person\n" % os.path.abspath(args.dst))
print("images", n, "boxes", boxes)