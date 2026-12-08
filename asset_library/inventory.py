import csv
import glob
import json
import os
import re
import sys
import time

from assetcat import category, status

root = os.path.expanduser(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
geo = os.path.join(root, "geometry")

manifests = {}
for path in sorted(glob.glob(os.path.join(geo, "*manifest*.json"))):
    for key, spec in json.load(open(path)).items():
        manifests[key] = (os.path.basename(path), spec)

mat_ids = set()
mat_path = os.path.join(root, "materials", "demo.mat")
if os.path.exists(mat_path):
    mat_ids = set(re.findall(r"^\s*ID\s*=\s*(\S+)", open(mat_path).read(), re.M))

files = sorted(glob.glob(os.path.join(geo, "*.obj")) + glob.glob(os.path.join(geo, "retired", "*.obj")))
rows = []
for path in files:
    name = os.path.splitext(os.path.basename(path))[0]
    retired = os.path.basename(os.path.dirname(path)) == "retired"
    lo = [1e18] * 3
    hi = [-1e18] * 3
    tris = 0
    mats = set()
    for line in open(path):
        if line.startswith("v "):
            p = [float(t) for t in line.split()[1:4]]
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
        elif line.startswith("f "):
            tris += len(line.split()) - 3
        elif line.startswith("usemtl "):
            mats.add(line.split()[1])
    ext = [round(hi[k] - lo[k], 3) for k in range(3)]
    entry = manifests.get(name)
    mname = entry[0] if entry else ""
    if entry:
        ok = all(abs(ext[k] - entry[1]["extent"][k]) < 0.01 for k in range(3))
        mcheck = "OK" if ok else "MISMATCH"
    else:
        mcheck = "none"
    missing = sorted(m for m in mats if mat_ids and m not in mat_ids)
    rows.append({
        "name": name, "category": category(name), "status": "retired" if retired else status(name),
        "tris": tris, "x": ext[0], "y": ext[1], "z": ext[2], "materials": " ".join(sorted(mats)),
        "kb": round(os.path.getsize(path) / 1024.0, 1),
        "modified": time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(path))),
        "manifest": mname, "manifest_check": mcheck, "missing_materials": " ".join(missing),
    })

with open(os.path.join(root, "inventory.csv"), "w", newline="") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

active = [r for r in rows if r["status"] in ("active", "optional retire")]
print("meshes found: %d, active: %d, retired or retire candidates: %d" % (len(rows), len(active), len(rows) - len(active)))
for cat in sorted({r["category"] for r in active}):
    group = [r for r in active if r["category"] == cat]
    print("\n%s: %d meshes, %d triangles" % (cat, len(group), sum(r["tris"] for r in group)))
    print("  " + ", ".join(r["name"] for r in group))

print("\nnot in any manifest:")
for r in rows:
    if r["manifest_check"] == "none":
        print("  %-28s %-18s %s" % (r["name"], r["status"], r["materials"]))
print("\nproblems (manifest mismatch or material missing from demo.mat):")
for r in rows:
    if r["manifest_check"] == "MISMATCH" or r["missing_materials"]:
        print("  %s mismatch=%s missing=%s" % (r["name"], r["manifest_check"], r["missing_materials"]))
print("\nlife jacket rows:")
for r in rows:
    if any(w in r["name"].lower() for w in ("life", "vest", "jacket")):
        print("  %s %s x%.3f y%.3f z%.3f tris %d materials %s modified %s" % (r["name"], r["status"], r["x"], r["y"], r["z"], r["tris"], r["materials"], r["modified"]))
print("\nwritten", os.path.join(root, "inventory.csv"))
