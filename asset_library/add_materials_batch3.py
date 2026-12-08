import datetime
import os
import re
import shutil
import sys

root = sys.argv[1] if len(sys.argv) > 1 else "materials"

curves = {
    "skin_light.txt": [(0.40, 0.18), (0.50, 0.30), (0.60, 0.45), (0.70, 0.55), (0.85, 0.58), (1.00, 0.58), (1.50, 0.35), (2.50, 0.15)],
    "skin_medium.txt": [(0.40, 0.10), (0.50, 0.18), (0.60, 0.30), (0.70, 0.40), (0.85, 0.45), (1.00, 0.47), (1.50, 0.30), (2.50, 0.12)],
    "skin_dark.txt": [(0.40, 0.05), (0.50, 0.08), (0.60, 0.12), (0.70, 0.18), (0.85, 0.24), (1.00, 0.27), (1.50, 0.20), (2.50, 0.08)],
    "pfd_red.txt": [(0.40, 0.04), (0.50, 0.05), (0.60, 0.10), (0.62, 0.40), (0.65, 0.60), (0.70, 0.65), (0.85, 0.65), (1.00, 0.65), (2.50, 0.55)],
    "pfd_yellow.txt": [(0.40, 0.05), (0.50, 0.30), (0.55, 0.65), (0.60, 0.75), (0.70, 0.78), (0.85, 0.78), (1.00, 0.78), (2.50, 0.65)],
    "pfd_black.txt": [(0.40, 0.04), (0.50, 0.04), (0.60, 0.04), (0.70, 0.05), (0.85, 0.05), (1.00, 0.05), (2.50, 0.05)],
    "neoprene_black.txt": [(0.40, 0.03), (0.50, 0.03), (0.60, 0.03), (0.70, 0.04), (0.85, 0.05), (1.00, 0.06), (2.50, 0.05)],
    "neoprene_blue.txt": [(0.40, 0.10), (0.45, 0.20), (0.50, 0.10), (0.60, 0.05), (0.70, 0.04), (0.85, 0.06), (1.00, 0.07), (2.50, 0.05)],
    "fabric_white.txt": [(0.40, 0.70), (0.50, 0.78), (0.60, 0.80), (0.70, 0.80), (0.85, 0.78), (1.00, 0.75), (2.50, 0.50)],
    "fabric_bright.txt": [(0.40, 0.06), (0.50, 0.25), (0.55, 0.45), (0.60, 0.20), (0.70, 0.12), (0.85, 0.50), (1.00, 0.55), (2.50, 0.40)],
    "fabric_camo.txt": [(0.40, 0.05), (0.50, 0.08), (0.55, 0.12), (0.60, 0.10), (0.70, 0.12), (0.85, 0.30), (1.00, 0.32), (2.50, 0.20)],
    "rubber_black.txt": [(0.40, 0.04), (0.50, 0.04), (0.60, 0.04), (0.70, 0.05), (0.85, 0.05), (1.00, 0.06), (2.50, 0.05)],
    "tape_white.txt": [(0.40, 0.65), (0.50, 0.75), (0.60, 0.78), (0.70, 0.78), (0.85, 0.75), (1.00, 0.72), (2.50, 0.50)],
    "raft_yellow.txt": [(0.40, 0.05), (0.50, 0.30), (0.55, 0.65), (0.60, 0.75), (0.70, 0.78), (0.85, 0.78), (1.00, 0.78), (2.50, 0.65)],
    "hull_white.txt": [(0.40, 0.68), (0.50, 0.72), (0.60, 0.72), (0.70, 0.72), (0.85, 0.70), (1.00, 0.68), (1.50, 0.55), (2.50, 0.35)],
    "boat_gray.txt": [(0.40, 0.30), (0.50, 0.33), (0.60, 0.35), (0.70, 0.35), (0.85, 0.35), (1.00, 0.34), (1.50, 0.30), (2.50, 0.20)],
    "boat_black.txt": [(0.40, 0.04), (0.50, 0.04), (0.60, 0.04), (0.70, 0.05), (0.85, 0.05), (1.00, 0.06), (2.50, 0.05)],
    "boat_navy.txt": [(0.40, 0.06), (0.45, 0.09), (0.50, 0.06), (0.60, 0.04), (0.70, 0.04), (0.85, 0.08), (1.00, 0.10), (2.50, 0.06)],
    "boat_blue.txt": [(0.40, 0.12), (0.45, 0.30), (0.50, 0.22), (0.60, 0.08), (0.70, 0.06), (0.85, 0.20), (1.00, 0.22), (2.50, 0.12)],
    "boat_red.txt": [(0.40, 0.04), (0.50, 0.05), (0.60, 0.12), (0.62, 0.40), (0.65, 0.55), (0.70, 0.60), (0.85, 0.60), (1.00, 0.60), (2.50, 0.50)],
    "boat_orange.txt": [(0.40, 0.04), (0.50, 0.06), (0.55, 0.12), (0.58, 0.40), (0.60, 0.60), (0.70, 0.68), (0.85, 0.70), (1.00, 0.70), (2.50, 0.60)],
    "boat_yellow.txt": [(0.40, 0.05), (0.50, 0.30), (0.55, 0.65), (0.60, 0.75), (0.70, 0.78), (0.85, 0.78), (1.00, 0.78), (2.50, 0.65)],
    "boat_green.txt": [(0.40, 0.04), (0.50, 0.12), (0.55, 0.25), (0.60, 0.10), (0.70, 0.06), (0.85, 0.45), (1.00, 0.45), (2.50, 0.25)],
    "boat_tan.txt": [(0.40, 0.08), (0.50, 0.14), (0.60, 0.22), (0.70, 0.28), (0.85, 0.32), (1.00, 0.34), (1.50, 0.30), (2.50, 0.20)],
}

entries = [
    ("skin_light", "skin, light (placeholder)", "0.9000, 0.7500, 0.6500", "skin_light.txt", 303.0),
    ("skin_medium", "skin, medium (placeholder)", "0.7500, 0.5500, 0.4000", "skin_medium.txt", 303.0),
    ("skin_dark", "skin, dark (placeholder)", "0.4000, 0.2500, 0.2000", "skin_dark.txt", 303.0),
    ("pfd_orange", "life jacket, orange (placeholder)", "1.0000, 0.5000, 0.0000", "orange_jacket.txt", 288.0),
    ("pfd_red", "life jacket, red (placeholder)", "0.9000, 0.1000, 0.1000", "pfd_red.txt", 288.0),
    ("pfd_yellow", "life jacket, yellow (placeholder)", "1.0000, 0.9000, 0.1000", "pfd_yellow.txt", 288.0),
    ("pfd_black", "life jacket, black (placeholder)", "0.1000, 0.1000, 0.1000", "pfd_black.txt", 288.0),
    ("suit_orange", "immersion suit, orange (placeholder)", "1.0000, 0.5000, 0.0000", "orange_jacket.txt", 290.0),
    ("suit_red", "immersion suit, red (placeholder)", "0.9000, 0.1000, 0.1000", "pfd_red.txt", 290.0),
    ("neoprene_black", "wetsuit, black (placeholder)", "0.1000, 0.1000, 0.1000", "neoprene_black.txt", 290.0),
    ("neoprene_blue", "wetsuit, blue (placeholder)", "0.1000, 0.2000, 0.6000", "neoprene_blue.txt", 290.0),
    ("fabric_white", "fabric, white (placeholder)", "0.9500, 0.9500, 0.9500", "fabric_white.txt", 289.0),
    ("fabric_dark", "fabric, dark (placeholder)", "0.1000, 0.1000, 0.3000", "person_clothing.txt", 289.0),
    ("fabric_bright", "fabric, bright (placeholder)", "0.2000, 0.9000, 0.3000", "fabric_bright.txt", 289.0),
    ("fabric_camo", "fabric, camouflage (placeholder)", "0.3000, 0.4000, 0.2000", "fabric_camo.txt", 289.0),
    ("raft_tube_black", "raft tube, black rubber (placeholder)", "0.1000, 0.1000, 0.1000", "rubber_black.txt", 288.0),
    ("raft_trim_white", "raft reflective trim (placeholder)", "0.9000, 0.9000, 0.9000", "tape_white.txt", 288.0),
    ("raft_yellow", "aircraft raft, yellow (placeholder)", "1.0000, 0.9000, 0.1000", "raft_yellow.txt", 288.0),
    ("boat_white", "boat, white (placeholder)", "0.9000, 0.9000, 0.9000", "hull_white.txt", 289.0),
    ("boat_gray", "boat, gray (placeholder)", "0.4500, 0.4500, 0.4500", "boat_gray.txt", 289.0),
    ("boat_black", "boat, black (placeholder)", "0.0500, 0.0500, 0.0500", "boat_black.txt", 289.0),
    ("boat_navy", "boat, navy (placeholder)", "0.0300, 0.0500, 0.1500", "boat_navy.txt", 289.0),
    ("boat_blue", "boat, blue (placeholder)", "0.1000, 0.2500, 0.7500", "boat_blue.txt", 289.0),
    ("boat_red", "boat, red (placeholder)", "0.8000, 0.0800, 0.0500", "boat_red.txt", 289.0),
    ("boat_orange", "boat, orange (placeholder)", "0.9500, 0.4000, 0.0500", "boat_orange.txt", 289.0),
    ("boat_yellow", "boat, yellow (placeholder)", "0.9500, 0.8000, 0.1000", "boat_yellow.txt", 289.0),
    ("boat_green", "boat, green (placeholder)", "0.1000, 0.6000, 0.1500", "boat_green.txt", 289.0),
    ("boat_tan", "boat, tan (placeholder)", "0.5500, 0.4000, 0.2500", "boat_tan.txt", 289.0),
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
