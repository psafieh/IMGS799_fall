import argparse
import json
import os

from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--weights", required=True)
ap.add_argument("--data", required=True)
ap.add_argument("--split", default="test")
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--device", default="0")
ap.add_argument("--name", default="eval_other")
args = ap.parse_args()

model = YOLO(args.weights)
m = model.val(
    data=args.data, split=args.split, imgsz=args.imgsz, device=args.device,
    conf=0.001, iou=0.6, plots=False,
    project=os.path.dirname(os.path.dirname(args.weights)), name=args.name, exist_ok=True,
)
print(json.dumps({
    "weights": args.weights, "data": args.data, "split": args.split,
    "precision": float(m.box.mp), "recall": float(m.box.mr),
    "map50": float(m.box.map50), "map50_95": float(m.box.map),
}, indent=2))