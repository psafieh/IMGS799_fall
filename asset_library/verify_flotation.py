import json
import os
import sys

folder = sys.argv[1] if len(sys.argv) > 1 else "geometry"
manifest = json.load(open(os.path.join(folder, "flotation_manifest.json")))
bad = 0
for name, spec in sorted(manifest.items()):
    path = os.path.join(folder, name + ".obj")
    if not os.path.exists(path):
        print(name, "MISSING FILE")
        bad += 1
        continue
    verts = []
    mats = set()
    for line in open(path):
        if line.startswith("v "):
            verts.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("usemtl "):
            mats.add(line.split()[1])
    ext = [max(p[k] for p in verts) - min(p[k] for p in verts) for k in range(3)]
    ok_dim = all(abs(ext[k] - spec["extent"][k]) < 0.01 for k in range(3))
    ok_mat = sorted(mats) == spec["materials"]
    bad += 0 if (ok_dim and ok_mat) else 1
    print(name, "dims", "OK" if ok_dim else "BAD", [round(e, 3) for e in ext], "materials", "OK" if ok_mat else "BAD", sorted(mats))
print("entries:", len(manifest), "problems:", bad)
