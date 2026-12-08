import datetime
import os
import re
import shutil
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "materials"

curves = {
    "seaweed_green.txt": [(0.40, 0.03), (0.50, 0.06), (0.55, 0.10), (0.60, 0.07), (0.70, 0.05), (0.85, 0.40), (1.00, 0.42), (2.50, 0.20)],
    "otter_dark.txt": [(0.40, 0.04), (0.50, 0.05), (0.60, 0.06), (0.70, 0.08), (0.85, 0.12), (1.00, 0.14), (1.50, 0.10), (2.50, 0.06)],
    "goose_brown.txt": [(0.40, 0.05), (0.50, 0.07), (0.60, 0.10), (0.70, 0.13), (0.85, 0.20), (1.00, 0.22), (1.50, 0.16), (2.50, 0.08)],
    "eagle_brown.txt": [(0.40, 0.04), (0.50, 0.06), (0.60, 0.09), (0.70, 0.12), (0.85, 0.18), (1.00, 0.20), (1.50, 0.14), (2.50, 0.07)],
    "bird_gray.txt": [(0.40, 0.18), (0.50, 0.22), (0.60, 0.24), (0.70, 0.25), (0.85, 0.27), (1.00, 0.27), (1.50, 0.20), (2.50, 0.12)],
    "bird_white.txt": [(0.40, 0.75), (0.50, 0.80), (0.60, 0.82), (0.70, 0.82), (0.85, 0.80), (1.00, 0.78), (1.50, 0.55), (2.50, 0.30)],
    "bird_brown.txt": [(0.40, 0.06), (0.50, 0.08), (0.60, 0.12), (0.70, 0.16), (0.85, 0.22), (1.00, 0.24), (1.50, 0.18), (2.50, 0.09)],
    "bird_dark.txt": [(0.40, 0.03), (0.50, 0.04), (0.60, 0.05), (0.70, 0.06), (0.85, 0.09), (1.00, 0.10), (1.50, 0.08), (2.50, 0.05)],
}

entries = [
    ("seaweed_green", "seaweed, floating (placeholder)", "0.2000, 0.4000, 0.1500", "seaweed_green.txt", 288.0),
    ("otter_dark", "otter fur, wet (placeholder)", "0.2000, 0.1500, 0.1000", "otter_dark.txt", 291.0),
    ("goose_brown", "goose plumage (placeholder)", "0.4000, 0.3500, 0.3000", "goose_brown.txt", 312.0),
    ("eagle_brown", "eagle plumage (placeholder)", "0.3000, 0.2500, 0.2000", "eagle_brown.txt", 312.0),
    ("bird_gray", "bird plumage, gray (placeholder)", "0.5000, 0.5000, 0.5000", "bird_gray.txt", 312.0),
    ("bird_white", "bird plumage, white (placeholder)", "0.9500, 0.9500, 0.9500", "bird_white.txt", 312.0),
    ("bird_brown", "bird plumage, brown (placeholder)", "0.4000, 0.3000, 0.2000", "bird_brown.txt", 312.0),
    ("bird_dark", "bird plumage, dark (placeholder)", "0.1000, 0.1000, 0.1000", "bird_dark.txt", 312.0),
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
