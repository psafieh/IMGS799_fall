import struct
import sys
import zlib

import numpy as np

from hdrio import load

hdr_path = sys.argv[1]
row0, row1, col0, col1, scale = [int(v) for v in sys.argv[2:7]]
out_path = sys.argv[7]

CLASSES = {
    "person": ((255, 40, 40), [6, 7, 8] + list(range(15, 30))),
    "flotation": ((0, 220, 220), [9, 11]),
    "raft": ((255, 220, 0), [4, 30, 31, 32]),
    "boat": ((40, 120, 255), [12, 13] + list(range(33, 43))),
    "debris": ((40, 200, 80), [5, 10, 43, 44]),
    "rock": ((150, 150, 150), [14]),
    "wildlife": ((255, 60, 255), [45, 46]),
    "buoy": ((255, 140, 0), list(range(47, 52))),
}

cube, names = load(hdr_path[:-4])
band = cube[[i for i, n in enumerate(names) if "dominant material" in n][0]]
labels = np.nan_to_num(band[row0:row1, col0:col1], nan=0).astype(int)
img = np.full(labels.shape + (3,), 18, dtype=np.uint8)
for cname, (color, idx) in CLASSES.items():
    mask = np.isin(labels, idx)
    img[mask] = color
    print("%-9s color %s pixels %d" % (cname, color, int(mask.sum())))
img = np.repeat(np.repeat(img, scale, axis=0), scale, axis=1)
height, width, _ = img.shape


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


rows = b"".join(b"\x00" + np.ascontiguousarray(img[r]).tobytes() for r in range(height))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(rows))
png += chunk(b"IEND", b"")
open(out_path, "wb").write(png)
print("written", out_path, width, height)
