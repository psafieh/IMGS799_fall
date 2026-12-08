import argparse
import os
import random
import struct
import zlib

import numpy as np


def read_png(path):
    data = open(path, "rb").read()
    pos = 8
    idat = b""
    w = h = 0
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        if tag == b"IHDR":
            w, h = struct.unpack(">II", body[:8])
        elif tag == b"IDAT":
            idat += body
        pos += 12 + n
    raw = np.frombuffer(zlib.decompress(idat), dtype=np.uint8).reshape(h, 1 + w * 3)
    return raw[:, 1:].reshape(h, w, 3)


def write_png(path, rgb8):
    h, w, _ = rgb8.shape

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + np.ascontiguousarray(rgb8[r]).tobytes() for r in range(h))
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


def boxes_of(path, w, h):
    out = []
    for line in open(path):
        p = line.split()
        if len(p) == 5:
            cx, cy, bw, bh = [float(v) for v in p[1:]]
            out.append(((cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h))
    return out


def draw(img, boxes, scale):
    big = np.repeat(np.repeat(img, scale, axis=0), scale, axis=1).copy()
    for b in boxes:
        x0, y0, x1, y1 = [int(round(v * scale)) for v in b]
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, big.shape[1] - 2), min(y1, big.shape[0] - 2)
        big[y0:y1 + 1, x0:x0 + 2] = (0, 255, 0)
        big[y0:y1 + 1, x1:x1 + 2] = (0, 255, 0)
        big[y0:y0 + 2, x0:x1 + 2] = (0, 255, 0)
        big[y1:y1 + 2, x0:x1 + 2] = (0, 255, 0)
    return big


ap = argparse.ArgumentParser()
ap.add_argument("--root", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
ap.add_argument("--split", default="test")
ap.add_argument("--n", type=int, default=12)
ap.add_argument("--cols", type=int, default=4)
ap.add_argument("--scale", type=int, default=2)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--negatives", action="store_true")
ap.add_argument("--out", default="")
args = ap.parse_args()

lab_dir = os.path.join(args.root, "labels", args.split)
names = sorted(os.path.splitext(f)[0] for f in os.listdir(lab_dir))
if args.negatives:
    pool = [n for n in names if os.path.getsize(os.path.join(lab_dir, n + ".txt")) == 0]
else:
    pool = [n for n in names if os.path.getsize(os.path.join(lab_dir, n + ".txt")) > 0]
random.Random(args.seed).shuffle(pool)
picks = pool[:args.n]
tiles = []
for n in picks:
    img = read_png(os.path.join(args.root, "images", args.split, n + ".png"))
    h, w, _ = img.shape
    tiles.append(draw(img, boxes_of(os.path.join(lab_dir, n + ".txt"), w, h), args.scale))
    print(n)
th, tw, _ = tiles[0].shape
rows = (len(tiles) + args.cols - 1) // args.cols
gap = 6
sheet = np.full((rows * th + (rows - 1) * gap, args.cols * tw + (args.cols - 1) * gap, 3), 30, dtype=np.uint8)
for i, t in enumerate(tiles):
    r, c = divmod(i, args.cols)
    sheet[r * (th + gap):r * (th + gap) + th, c * (tw + gap):c * (tw + gap) + tw] = t
out = args.out or os.path.expanduser("~/imgs799/report/figures/contact_sheet_%s.png" % ("neg" if args.negatives else "pos"))
write_png(out, sheet)
print("written", out, sheet.shape[1], sheet.shape[0])