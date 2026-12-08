import argparse
import json
import os
import random

import yaml
from ultralytics import YOLO


def parse():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/home/ps6253/imgs799/datasets/dataset_v1_final/dataset.yaml")
    ap.add_argument("--model", default="yolov8n.pt")
    ap.add_argument("--imgsz", type=int, default=640)
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--patience", type=int, default=20)
    ap.add_argument("--batch", type=int, default=64)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="0")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--project", default="/home/ps6253/imgs799/runs/yolo")
    ap.add_argument("--name", default="")
    ap.add_argument("--preds", type=int, default=16)
    return ap.parse_args()


def summary(m):
    return {"precision": float(m.box.mp), "recall": float(m.box.mr), "map50": float(m.box.map50), "map50_95": float(m.box.map)}


def main():
    args = parse()
    stem = os.path.splitext(os.path.basename(args.model))[0]
    name = args.name or "%s_sz%d_seed%d" % (stem, args.imgsz, args.seed)
    model = YOLO(args.model)
    model.train(
        data=args.data, imgsz=args.imgsz, epochs=args.epochs, patience=args.patience,
        batch=args.batch, seed=args.seed, device=args.device, workers=args.workers,
        project=args.project, name=name, exist_ok=True, deterministic=True,
        flipud=0.5, fliplr=0.5, mosaic=1.0, close_mosaic=10,
        hsv_h=0.01, hsv_s=0.3, hsv_v=0.3, degrees=0.0, scale=0.3, mixup=0.0,
        cache="ram", plots=True,
    )
    save_dir = str(model.trainer.save_dir)
    best = os.path.join(save_dir, "weights", "best.pt")
    if not os.path.exists(best):
        best = os.path.join(save_dir, "weights", "last.pt")
    best_model = YOLO(best)
    out = {"name": name, "seed": args.seed, "imgsz": args.imgsz, "model": args.model, "weights": best}
    for split in ("val", "test"):
        m = best_model.val(
            data=args.data, split=split, imgsz=args.imgsz, batch=args.batch,
            device=args.device, conf=0.001, iou=0.6, plots=(split == "test"),
            project=save_dir, name="eval_" + split, exist_ok=True,
        )
        out[split] = summary(m)
    cfg = yaml.safe_load(open(args.data))
    split_name = os.path.basename(cfg["test"])
    img_dir = os.path.join(cfg["path"], "images", split_name)
    lab_dir = os.path.join(cfg["path"], "labels", split_name)
    positives = [f for f in sorted(os.listdir(lab_dir)) if os.path.getsize(os.path.join(lab_dir, f)) > 0]
    random.Random(args.seed).shuffle(positives)
    picks = [os.path.join(img_dir, os.path.splitext(f)[0] + ".png") for f in positives[: args.preds]]
    if picks:
        best_model.predict(
            source=picks, imgsz=args.imgsz, conf=0.25, device=args.device,
            save=True, project=save_dir, name="preds", exist_ok=True, line_width=1,
        )
    with open(os.path.join(save_dir, "results.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    table = os.path.join(args.project, "results.csv")
    new = not os.path.exists(table)
    with open(table, "a") as fh:
        if new:
            fh.write("name,seed,imgsz,val_precision,val_recall,val_map50,val_map50_95,test_precision,test_recall,test_map50,test_map50_95\n")
        v, t = out["val"], out["test"]
        fh.write("%s,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n" % (
            name, args.seed, args.imgsz, v["precision"], v["recall"], v["map50"], v["map50_95"],
            t["precision"], t["recall"], t["map50"], t["map50_95"]))
    print(json.dumps(out, indent=2))


main()