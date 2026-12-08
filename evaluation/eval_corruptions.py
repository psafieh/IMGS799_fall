import argparse
import csv
import glob
import os
import statistics as st

from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--corrupt", default="/home/ps6253/imgs799/datasets/corrupt")
ap.add_argument("--weights", default="/home/ps6253/imgs799/runs/yolo/yolov8n_sz640_seed*/weights/best.pt")
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--device", default="0")
ap.add_argument("--out", default="/home/ps6253/imgs799/runs/yolo/corruption_results.csv")
args = ap.parse_args()

weights = sorted(glob.glob(args.weights))
conditions = sorted(d for d in os.listdir(args.corrupt) if os.path.exists(os.path.join(args.corrupt, d, "dataset.yaml")))
models = [YOLO(w) for w in weights]
rows = []
for cond in conditions:
    data = os.path.join(args.corrupt, cond, "dataset.yaml")
    for w, model in zip(weights, models):
        m = model.val(data=data, split="test", imgsz=args.imgsz, device=args.device, conf=0.001, iou=0.6,
                      plots=False, verbose=False, project=os.path.join(args.corrupt, "_val"), name="tmp", exist_ok=True)
        rows.append({"condition": cond, "weights": w, "precision": float(m.box.mp), "recall": float(m.box.mr),
                     "map50": float(m.box.map50), "map50_95": float(m.box.map)})
with open(args.out, "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    wr.writeheader()
    wr.writerows(rows)
print("%-10s %8s %8s %8s %8s" % ("condition", "recall", "mAP50", "std", "mAP50-95"))
for cond in conditions:
    sel = [r for r in rows if r["condition"] == cond]
    m50 = [r["map50"] for r in sel]
    print("%-10s %8.3f %8.3f %8.3f %8.3f" % (cond, st.mean(r["recall"] for r in sel), st.mean(m50),
                                              st.stdev(m50) if len(m50) > 1 else 0.0, st.mean(r["map50_95"] for r in sel)))