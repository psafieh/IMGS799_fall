import argparse
import glob
import os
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


def to8(x):
    return np.clip(x + 0.5, 0, 255).astype(np.uint8)


def blur(img, sigma):
    radius = max(1, int(np.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
    k /= k.sum()
    out = img.astype(np.float32)
    pad = np.pad(out, ((radius, radius), (0, 0), (0, 0)), mode="edge")
    out = sum(k[i] * pad[i:i + img.shape[0]] for i in range(len(k)))
    pad = np.pad(out, ((0, 0), (radius, radius), (0, 0)), mode="edge")
    out = sum(k[i] * pad[:, i:i + img.shape[1]] for i in range(len(k)))
    return to8(out)


def noise(img, sigma, seed):
    rng = np.random.default_rng(seed)
    return to8(img.astype(np.float32) + rng.normal(0.0, sigma, img.shape))


def gain(img, g):
    lin = (img.astype(np.float32) / 255.0) ** 2.2
    return to8(255.0 * np.clip(lin * g, 0.0, 1.0) ** (1.0 / 2.2))


def coarse(img, k):
    h, w, c = img.shape
    small = img.astype(np.float32).reshape(h // k, k, w // k, k, c).mean(axis=(1, 3))
    return to8(np.repeat(np.repeat(small, k, axis=0), k, axis=1))


CONDITIONS = [
    ("clean", lambda i, s: i),
    ("blur0.5", lambda i, s: blur(i, 0.5)),
    ("blur1.0", lambda i, s: blur(i, 1.0)),
    ("blur1.5", lambda i, s: blur(i, 1.5)),
    ("blur2.0", lambda i, s: blur(i, 2.0)),
    ("blur3.0", lambda i, s: blur(i, 3.0)),
    ("noise4", lambda i, s: noise(i, 4, s)),
    ("noise8", lambda i, s: noise(i, 8, s)),
    ("noise16", lambda i, s: noise(i, 16, s)),
    ("noise32", lambda i, s: noise(i, 32, s)),
    ("gain0.5", lambda i, s: gain(i, 0.5)),
    ("gain2.0", lambda i, s: gain(i, 2.0)),
    ("gsd2x", lambda i, s: coarse(i, 2)),
    ("gsd4x", lambda i, s: coarse(i, 4)),
]

ap = argparse.ArgumentParser()
ap.add_argument("--src", default="/home/ps6253/imgs799/datasets/dataset_v1_final")
ap.add_argument("--dst", default="/home/ps6253/imgs799/datasets/corrupt")
args = ap.parse_args()

files = sorted(glob.glob(os.path.join(args.src, "images", "test", "*.png")))
for name, fn in CONDITIONS:
    root = os.path.join(args.dst, name)
    for sub in ("images", "labels"):
        os.makedirs(os.path.join(root, sub, "test"), exist_ok=True)
    for path in files:
        stem = os.path.splitext(os.path.basename(path))[0]
        write_png(os.path.join(root, "images", "test", stem + ".png"), fn(read_png(path), zlib.crc32(stem.encode())))
        shutil.copy(os.path.join(args.src, "labels", "test", stem + ".txt"), os.path.join(root, "labels", "test", stem + ".txt"))
    with open(os.path.join(root, "dataset.yaml"), "w") as fh:
        fh.write("path: %s\ntrain: images/test\nval: images/test\ntest: images/test\nnames:\n  0: person\n" % root)
    print("built", name, len(files))