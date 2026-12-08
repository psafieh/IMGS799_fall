import argparse
import os

import torch
import torch.nn.functional as F
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="/home/ps6253/imgs799/datasets/ablate_varied/dataset.yaml")
ap.add_argument("--model", default="yolov8n.pt")
ap.add_argument("--name", default="aug_seed0")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--device", default="2")
ap.add_argument("--batch", type=int, default=32)
ap.add_argument("--epochs", type=int, default=100)
ap.add_argument("--patience", type=int, default=20)
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--blur_max", type=float, default=1.5)
ap.add_argument("--noise_max", type=float, default=10.0)
ap.add_argument("--prob", type=float, default=0.8)
ap.add_argument("--up", type=float, default=2.5)
ap.add_argument("--project", default="/home/ps6253/imgs799/runs/yolo")
args = ap.parse_args()


def kernel(sigma, device):
    radius = max(1, int(torch.ceil(torch.tensor(3.0 * sigma)).item()))
    x = torch.arange(-radius, radius + 1, device=device, dtype=torch.float32)
    k = torch.exp(-0.5 * (x / sigma) ** 2)
    return k / k.sum(), radius


def blur(img, sigma):
    k, r = kernel(sigma, img.device)
    c = img.shape[1]
    kh = k.view(1, 1, 1, -1).repeat(c, 1, 1, 1)
    kv = k.view(1, 1, -1, 1).repeat(c, 1, 1, 1)
    out = F.conv2d(F.pad(img, (r, r, 0, 0), mode="replicate"), kh, groups=c)
    return F.conv2d(F.pad(out, (0, 0, r, r), mode="replicate"), kv, groups=c)


def corrupt(x):
    h, w = x.shape[2], x.shape[3]
    sh, sw = max(1, int(round(h / args.up))), max(1, int(round(w / args.up)))
    for i in range(x.shape[0]):
        if torch.rand(1).item() > args.prob:
            continue
        sigma = torch.rand(1).item() * args.blur_max * args.up
        if sigma > 0.3 * args.up:
            x[i:i + 1] = blur(x[i:i + 1], sigma)
        std = torch.rand(1).item() * args.noise_max / 255.0
        small = torch.randn(1, x.shape[1], sh, sw, device=x.device) * std
        x[i:i + 1] = x[i:i + 1] + F.interpolate(small, size=(h, w), mode="bilinear", align_corners=False)
    return x.clamp(0.0, 1.0)


def on_start(trainer):
    original = trainer.preprocess_batch

    def wrapped(batch):
        batch = original(batch)
        batch["img"] = corrupt(batch["img"].float())
        return batch

    trainer.preprocess_batch = wrapped
    print("augmentation active: blur 0 to %.1f px, noise 0 to %.0f counts, prob %.2f" % (args.blur_max, args.noise_max, args.prob))


model = YOLO(args.model)
model.add_callback("on_train_start", on_start)
model.train(
    data=args.data, imgsz=args.imgsz, epochs=args.epochs, patience=args.patience,
    batch=args.batch, seed=args.seed, device=args.device, workers=8,
    project=args.project, name=args.name, exist_ok=True, deterministic=True,
    flipud=0.5, fliplr=0.5, mosaic=1.0, close_mosaic=10,
    hsv_h=0.01, hsv_s=0.3, hsv_v=0.3, scale=0.3, mixup=0.0, cache="ram", plots=True,
)
print("done", os.path.join(args.project, args.name, "weights", "best.pt"))