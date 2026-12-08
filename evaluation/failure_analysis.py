import argparse
import csv
import glob
import json
import os

from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--weights", required=True)
ap.add_argument("--data", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
ap.add_argument("--split", default="test")
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--conf", type=float, default=0.25)
ap.add_argument("--device", default="0")
ap.add_argument("--out", default="failure_analysis.csv")
args = ap.parse_args()


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def pad(box, p):
    return [box[0] - p, box[1] - p, box[2] + p, box[3] + p]


def read_labels(path, w, h):
    boxes = []
    for line in open(path):
        p = line.split()
        if len(p) == 5:
            cx, cy, bw, bh = [float(v) for v in p[1:]]
            boxes.append([(cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h])
    return boxes


files = sorted(glob.glob(os.path.join(args.data, "images", args.split, "*.png")))
model = YOLO(args.weights)
results = model.predict(source=files, imgsz=args.imgsz, conf=args.conf, device=args.device, verbose=False)

rows = []
fp = {}
empty_images = 0
empty_fp = 0
for path, r in zip(files, results):
    stem = os.path.splitext(os.path.basename(path))[0]
    h, w = r.orig_shape
    gt = read_labels(os.path.join(args.data, "labels", args.split, stem + ".txt"), w, h)
    objects = json.load(open(os.path.join(args.data, "meta", stem + ".json")))["objects"]
    people = [o for o in objects if o["class"] == "person" and o["labeled"]]
    boxes = r.boxes.xyxy.cpu().numpy().tolist()
    scores = r.boxes.conf.cpu().numpy().tolist()
    order = sorted(range(len(boxes)), key=lambda i: -scores[i])
    used = set()
    for g in gt:
        best, best_i = 0.0, -1
        for i in order:
            if i in used:
                continue
            v = iou(g, boxes[i])
            if v > best:
                best, best_i = v, i
        hit = best >= 0.5
        if hit:
            used.add(best_i)
        match = max(people, key=lambda o: iou(g, pad(o["box"], 1)), default=None)
        rows.append({"image": stem, "hit": int(hit), "iou": round(best, 3),
                     "mask_px": match["mask_px"] if match else -1,
                     "visible_fraction": match["visible_fraction"] if match else -1})
    n_fp = 0
    for i in order:
        if i in used:
            continue
        n_fp += 1
        source = "water or foam"
        top = 0.05
        for o in objects:
            v = iou(boxes[i], o["box"])
            if v > top:
                top = v
                source = o["class"] if (o["class"] != "person" or o["labeled"]) else "person (unlabeled)"
        fp[source] = fp.get(source, 0) + 1
    if not gt:
        empty_images += 1
        empty_fp += n_fp


def table(title, key, edges):
    print(title)
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = [x for x in rows if lo <= x[key] < hi]
        if sel:
            print("  %7.2f to %7.2f  n %4d  recall %.3f" % (lo, hi, len(sel), sum(x["hit"] for x in sel) / len(sel)))


print("ground-truth people:", len(rows), " found:", sum(x["hit"] for x in rows))
table("recall by mask pixels", "mask_px", [0, 15, 30, 45, 60, 1e9])
table("recall by visible fraction", "visible_fraction", [0.25, 0.5, 0.75, 0.9, 1.01])
print("false positives by source (person = duplicate or poorly placed box):")
for k, v in sorted(fp.items(), key=lambda t: -t[1]):
    print("  %-22s %d" % (k, v))
print("images with no people: %d, false positives on them: %d" % (empty_images, empty_fp))
with open(args.out, "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=["image", "hit", "iou", "mask_px", "visible_fraction"])
    wr.writeheader()
    wr.writerows(rows)