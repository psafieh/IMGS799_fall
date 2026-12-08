import argparse
import glob
import math
import os
import random
import shutil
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
    if raw[:, 0].any():
        raise ValueError("unsupported PNG filter: " + path)
    return raw[:, 1:].reshape(h, w, 3)


def write_png(path, rgb8):
    h, w, _ = rgb8.shape

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + np.ascontiguousarray(rgb8[r]).tobytes() for r in range(h))
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


def blur(img, sigma):
    radius = max(1, int(math.ceil(3 * sigma)))
    x = np.arange(-radius, radius + 1)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    out = img.astype(np.float32)
    pad = np.pad(out, ((radius, radius), (0, 0), (0, 0)), mode="edge")
    out = sum(k[i] * pad[i:i + img.shape[0]] for i in range(len(k)))
    pad = np.pad(out, ((0, 0), (radius, radius), (0, 0)), mode="edge")
    out = sum(k[i] * pad[:, i:i + img.shape[1]] for i in range(len(k)))
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


ap = argparse.ArgumentParser()
ap.add_argument("--src", default="dataset_v1")
ap.add_argument("--dst", default="dataset_v1_blur")
ap.add_argument("--smin", type=float, default=0.5)
ap.add_argument("--smax", type=float, default=1.2)
ap.add_argument("--seed", type=int, default=1)
args = ap.parse_args()

count = 0
for path in sorted(glob.glob(os.path.join(args.src, "images", "*", "*.png"))):
    rel = os.path.relpath(path, args.src)
    out = os.path.join(args.dst, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sigma = random.Random(zlib.crc32(os.path.basename(path).encode()) + args.seed).uniform(args.smin, args.smax)
    write_png(out, blur(read_png(path), sigma))
    count += 1
for sub in ("labels", "meta"):
    target = os.path.join(args.dst, sub)
    if not os.path.exists(target) and os.path.exists(os.path.join(args.src, sub)):
        shutil.copytree(os.path.join(args.src, sub), target)
text = open(os.path.join(args.src, "dataset.yaml")).read().splitlines()
text = ["path: " + os.path.abspath(args.dst) if line.startswith("path:") else line for line in text]
open(os.path.join(args.dst, "dataset.yaml"), "w").write("\n".join(text) + "\n")
print("blurred", count, "images ->", args.dst)