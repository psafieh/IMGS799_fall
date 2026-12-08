import struct
import sys
import zlib

import numpy as np

from hdrio import load

hdr_path = sys.argv[1]
row0, row1, col0, col1, scale = [int(v) for v in sys.argv[2:7]]
out_path = sys.argv[7]
mode = sys.argv[8] if len(sys.argv) > 8 else "material"
keys = {"material": "dominant material", "instance": "instance index", "geometry": "geometry index"}

cube, names = load(hdr_path[:-4])
band = np.nan_to_num(cube[[i for i, n in enumerate(names) if keys[mode] in n][0]], nan=-9999.0)
crop = band[row0:row1, col0:col1]

if mode == "material":
    gray = np.clip(crop * 17, 0, 255).astype(np.uint8)
else:
    values, counts = np.unique(band, return_counts=True)
    background = values[np.argmax(counts)]
    others = [v for v in np.unique(crop) if v != background]
    gray = np.zeros(crop.shape, dtype=np.uint8)
    for rank, v in enumerate(others):
        level = 255 if len(others) == 1 else 90 + int(165 * rank / (len(others) - 1))
        gray[crop == v] = level

gray = np.ascontiguousarray(np.repeat(np.repeat(gray, scale, axis=0), scale, axis=1))
height, width = gray.shape


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


rows = b"".join(b"\x00" + gray[r].tobytes() for r in range(height))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(rows))
png += chunk(b"IEND", b"")
open(out_path, "wb").write(png)
print("written", out_path, width, height, mode)
