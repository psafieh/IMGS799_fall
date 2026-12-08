import datetime
import os
import re
import shutil
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "materials"

curves = {
    "plastic_mixed.txt": [(0.40, 0.25), (0.50, 0.28), (0.60, 0.30), (0.70, 0.30), (0.85, 0.30), (1.00, 0.28), (1.50, 0.20), (2.50, 0.12)],
    "pile_mixed.txt": [(0.40, 0.12), (0.50, 0.16), (0.60, 0.20), (0.70, 0.22), (0.85, 0.25), (1.00, 0.26), (1.50, 0.20), (2.50, 0.12)],
    "bird_white.txt": [(0.40, 0.75), (0.50, 0.80), (0.60, 0.82), (0.70, 0.82), (0.85, 0.80), (1.00, 0.78), (1.50, 0.55), (2.50, 0.30)],
    "seal_dark.txt": [(0.40, 0.04), (0.50, 0.05), (0.60, 0.06), (0.70, 0.07), (0.85, 0.10), (1.00, 0.12), (1.50, 0.10), (2.50, 0.06)],
    "buoy_gray.txt": [(0.40, 0.25), (0.50, 0.28), (0.60, 0.30), (0.70, 0.30), (0.85, 0.30), (1.00, 0.30), (1.50, 0.25), (2.50, 0.15)],
    "buoy_red.txt": [(0.40, 0.04), (0.50, 0.05), (0.60, 0.10), (0.62, 0.40), (0.65, 0.58), (0.70, 0.62), (0.85, 0.62), (1.00, 0.62), (2.50, 0.50)],
    "buoy_green.txt": [(0.40, 0.04), (0.50, 0.14), (0.55, 0.30), (0.60, 0.12), (0.70, 0.06), (0.85, 0.45), (1.00, 0.45), (2.50, 0.25)],
    "buoy_yellow.txt": [(0.40, 0.05), (0.50, 0.30), (0.55, 0.65), (0.60, 0.75), (0.70, 0.78), (0.85, 0.78), (1.00, 0.78), (2.50, 0.65)],
    "buoy_white.txt": [(0.40, 0.70), (0.50, 0.78), (0.60, 0.80), (0.70, 0.80), (0.85, 0.78), (1.00, 0.75), (2.50, 0.50)],
}

entries = [
    ("plastic_mixed", "mixed plastic debris (placeholder)", "0.6000, 0.6000, 0.7000", "plastic_mixed.txt", 288.0),
    ("debris_pile", "mixed debris mat (placeholder)", "0.4000, 0.4000, 0.3000", "pile_mixed.txt", 288.0),
    ("bird_white", "seabird plumage, white (placeholder)", "0.9500, 0.9500, 0.9500", "bird_white.txt", 312.0),
    ("seal_dark", "seal fur, wet, dark (placeholder)", "0.2000, 0.2000, 0.2000", "seal_dark.txt", 290.0),
    ("buoy_body", "navigation buoy, body (placeholder)", "0.5000, 0.5000, 0.5000", "buoy_gray.txt", 288.0),
    ("buoy_red", "navigation buoy, red (placeholder)", "0.8000, 0.1000, 0.1000", "buoy_red.txt", 288.0),
    ("buoy_green", "navigation buoy, green (placeholder)", "0.1000, 0.6000, 0.2000", "buoy_green.txt", 288.0),
    ("buoy_yellow", "navigation buoy, yellow (placeholder)", "0.9500, 0.8000, 0.1000", "buoy_yellow.txt", 288.0),
    ("buoy_white", "navigation buoy, white (placeholder)", "0.9000, 0.9000, 0.9000", "buoy_white.txt", 288.0),
]


def entry_text(mid, name, color, curve, temp):
    lines = [
        "MATERIAL_ENTRY {",
        "    NAME = " + name,
        "    ID = " + mid,
        "    EDITOR_COLOR = " + color,
        "    DOUBLE_SIDED = TRUE",
        "",
        "    SURFACE_PROPERTIES {",
        "        REFLECTANCE_PROP_NAME = SimpleReflectance",
        "        REFLECTANCE_PROP {",
        "            TXT_FILENAME = " + curve,
        "        }",
        "    }",
        "",
        "    RAD_SOLVER_NAME = Simple",
        "    RAD_SOLVER {",
        "    }",
        "",
        "    TEMP_SOLVER_NAME = Fixed",
        "    TEMP_SOLVER {",
        "        TEMPERATURE = " + str(temp),
        "    }",
        "}",
        "",
    ]
    return "\n".join(lines)


mat_path = os.path.join(root, "demo.mat")
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup = mat_path + ".bak_" + stamp
shutil.copy(mat_path, backup)
print("backup written:", backup, file=sys.stderr)

for fname, rows in curves.items():
    path = os.path.join(root, fname)
    if not os.path.exists(path):
        full = [(0.30, rows[0][1])] + rows
        with open(path, "w") as fh:
            for wl, val in full:
                fh.write("%.2f %.2f\n" % (wl, val))

text = open(mat_path).read()
existing = re.findall(r"^\s*ID\s*=\s*(\S+)", text, re.M)
if not text.endswith("\n"):
    text += "\n"
added = []
for mid, name, color, curve, temp in entries:
    if not os.path.exists(os.path.join(root, curve)):
        print("missing spectral file", curve, file=sys.stderr)
        sys.exit(1)
    if mid not in existing:
        text += "\n" + entry_text(mid, name, color, curve, temp)
        existing.append(mid)
        added.append(mid)
open(mat_path, "w").write(text)
print("added %d new materials: %s" % (len(added), added), file=sys.stderr)

final = re.findall(r"^\s*ID\s*=\s*(\S+)", text, re.M)
for index, mid in enumerate(final, start=1):
    print(index, mid)
