import os
import re
import shutil
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "materials"

curves = {
    "barrel_blue.txt": [(0.30, 0.05), (0.40, 0.12), (0.45, 0.18), (0.50, 0.14), (0.60, 0.08), (0.70, 0.07), (0.80, 0.08), (1.00, 0.10), (2.50, 0.08)],
    "white_plastic.txt": [(0.30, 0.65), (0.40, 0.78), (0.50, 0.80), (0.60, 0.80), (0.70, 0.80), (0.80, 0.78), (1.00, 0.75), (1.50, 0.65), (2.50, 0.40)],
    "hull_white.txt": [(0.30, 0.55), (0.40, 0.68), (0.50, 0.72), (0.60, 0.72), (0.70, 0.72), (0.80, 0.70), (1.00, 0.68), (1.50, 0.55), (2.50, 0.35)],
    "cabin_gray.txt": [(0.30, 0.30), (0.40, 0.33), (0.50, 0.35), (0.60, 0.35), (0.70, 0.35), (0.80, 0.35), (1.00, 0.34), (1.50, 0.30), (2.50, 0.20)],
    "rock_wet.txt": [(0.30, 0.04), (0.40, 0.05), (0.50, 0.06), (0.60, 0.07), (0.70, 0.08), (0.80, 0.09), (1.00, 0.11), (1.50, 0.12), (2.50, 0.10)],
}

entries = [
    ("lifejacket_float", "standalone life jacket (placeholder)", "1.0000, 0.5000, 0.0000", "orange_jacket.txt", 288.0),
    ("debris_barrel", "plastic barrel (placeholder)", "0.2000, 0.3000, 0.7000", "barrel_blue.txt", 289.0),
    ("lifering", "life ring (placeholder)", "0.9000, 0.9000, 0.9000", "white_plastic.txt", 288.0),
    ("boat_hull", "boat hull (placeholder)", "0.8000, 0.8000, 0.8000", "hull_white.txt", 289.0),
    ("boat_cabin", "boat cabin (placeholder)", "0.5000, 0.5000, 0.5000", "cabin_gray.txt", 290.0),
    ("rock_dark", "wet dark rock (placeholder)", "0.3000, 0.3000, 0.3000", "rock_wet.txt", 292.0),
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
backup = mat_path + ".bak_batch1"
if not os.path.exists(backup):
    shutil.copy(mat_path, backup)

for fname, rows in curves.items():
    path = os.path.join(root, fname)
    if not os.path.exists(path):
        with open(path, "w") as fh:
            for wl, val in rows:
                fh.write("%.2f %.2f\n" % (wl, val))

text = open(mat_path).read()
existing = re.findall(r"^\s*ID\s*=\s*(\S+)", text, re.M)
if not text.endswith("\n"):
    text += "\n"
for mid, name, color, curve, temp in entries:
    if not os.path.exists(os.path.join(root, curve)):
        print("missing spectral file", curve)
        sys.exit(1)
    if mid not in existing:
        text += "\n" + entry_text(mid, name, color, curve, temp)
        existing.append(mid)
open(mat_path, "w").write(text)

final = re.findall(r"^\s*ID\s*=\s*(\S+)", text, re.M)
for index, mid in enumerate(final, start=1):
    print(index, mid)
