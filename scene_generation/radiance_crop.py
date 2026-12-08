import struct
import sys
import zlib

import numpy as np

from hdrio import load

hdr_path = sys.argv[1]
row0, row1, col0, col1, scale = [int(v) for v in sys.argv[2:7]]
out_path = sys.argv[7]
pct = float(sys.argv[8]) if len(sys.argv) > 8 else 99.5

cube, names = load(hdr_path[:-4])
picks = [[i for i, n in enumerate(names) if n.startswith(key)][0] for key in ("red", "green", "blue")]
rgb = np.nan_to_num(np.stack([cube[i] for i in picks], axis=-1)[row0:row1, col0:col1])
top = np.percentile(rgb, pct)
rgb8 = (255 * np.clip(rgb / top, 0, 1) ** 0.5).astype(np.uint8)
rgb8 = np.repeat(np.repeat(rgb8, scale, axis=0), scale, axis=1)
height, width, _ = rgb8.shape


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


rows = b"".join(b"\x00" + rgb8[r].tobytes() for r in range(height))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(rows))
png += chunk(b"IEND", b"")
open(out_path, "wb").write(png)
print("written", out_path, width, height, "stretch top", float(top))
