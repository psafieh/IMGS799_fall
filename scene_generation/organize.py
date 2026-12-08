import glob
import os
import shutil
import sys

from assetcat import category, FOLDERS

base = os.path.expanduser("~/imgs799")
src = os.path.join(base, "v2")
do = "--do" in sys.argv
plan = []
GROUPS = [
    "human rigged model", "octagonal raft 16-person", "aircraft raft", "boats pack",
    "standalone life jacket", "seagull", "goose", "eagle", "seal", "otter",
    "pigeon (floating birds)", "seaweed pack", "wooden pallet", "buoy",
    "trash (small items)", "garbage piles", "driftwood log",
]


def add(source, dest_dir):
    plan.append((source, os.path.join(base, dest_dir, os.path.basename(source))))


for path in sorted(glob.glob(os.path.join(src, "geometry", "*.obj"))):
    name = os.path.splitext(os.path.basename(path))[0]
    add(path, os.path.join("lib", "meshes", FOLDERS[category(name)]))
for path in sorted(glob.glob(os.path.join(src, "geometry", "retired", "*.obj"))):
    add(path, os.path.join("lib", "meshes", "retired"))
for path in sorted(glob.glob(os.path.join(src, "geometry", "*manifest*.json"))):
    add(path, os.path.join("lib", "registry", "manifests"))
for path in sorted(glob.glob(os.path.join(src, "materials", "*"))):
    if os.path.isfile(path) and ".bak" not in path:
        add(path, os.path.join("lib", "materials"))
for path in sorted(glob.glob(os.path.join(src, "materials", "demo.mat.bak*"))):
    add(path, os.path.join("lib", "registry", "backups"))
for pattern in ("objects*.csv", "label_key*.txt", "inventory.csv"):
    for path in sorted(glob.glob(os.path.join(src, pattern))):
        add(path, os.path.join("lib", "registry"))
for path in sorted(glob.glob(os.path.join(src, "*.py"))):
    add(path, "tools")

counts = {}
copied = 0
skipped = 0
for source, dest in plan:
    folder = os.path.relpath(os.path.dirname(dest), base)
    counts[folder] = counts.get(folder, 0) + 1
    if os.path.exists(dest):
        skipped += 1
        continue
    if do:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(source, dest)
    copied += 1

if do:
    for d in ("scenes", "runs", "docs", os.path.join("lib", "blender")):
        os.makedirs(os.path.join(base, d), exist_ok=True)
    log = os.path.join(base, "lib", "registry", "assets_log.csv")
    if not os.path.exists(log):
        with open(log, "w") as fh:
            fh.write("asset_group,source,author,license,url,date_downloaded,notes\n")
            for g in GROUPS:
                fh.write(g + ",,,,,,\n")

for folder in sorted(counts):
    print("%-34s %3d files" % (folder, counts[folder]))
print("%s: %d to copy, %d already present" % ("copied" if do else "dry run", copied, skipped))
