import glob
import os
import re
import sys

PROFILES = {
    "a": {"person_skin": "skin_light", "person_lifejacket": "pfd_red", "person_clothing": "fabric_dark"},
    "b": {"person_skin": "skin_medium", "person_lifejacket": "pfd_yellow", "person_clothing": "fabric_white"},
    "c": {"person_skin": "skin_dark", "person_lifejacket": "pfd_black", "person_clothing": "fabric_dark"},
    "d": {"person_skin": "skin_light", "person_lifejacket": "fabric_bright", "person_clothing": "fabric_dark"},
    "e": {"person_skin": "skin_medium", "person_lifejacket": "suit_orange", "person_clothing": "suit_orange"},
    "f": {"person_skin": "skin_light", "person_lifejacket": "neoprene_black", "person_clothing": "neoprene_black"},
    "g": {"person_skin": "skin_medium", "person_lifejacket": "neoprene_blue", "person_clothing": "neoprene_blue"},
    "h": {"person_skin": "skin_dark", "person_lifejacket": "fabric_camo", "person_clothing": "fabric_dark"},
}

ids = set(re.findall(r"^\s*ID\s*=\s*(\S+)", open("materials/demo.mat").read(), re.M))
needed = {m for p in PROFILES.values() for m in p.values()}
missing = sorted(needed - ids)
if missing:
    sys.exit("missing from demo.mat: " + ", ".join(missing))

made = 0
for path in sorted(glob.glob("geometry/H[0-9][0-9]_*.obj")):
    base = os.path.splitext(os.path.basename(path))[0]
    if "__" in base:
        continue
    lines = open(path).read().splitlines()
    for key, mapping in PROFILES.items():
        out = []
        for line in lines:
            if line.startswith("usemtl "):
                name = line.split()[1]
                line = "usemtl " + mapping.get(name, name)
            out.append(line)
        open("geometry/%s__%s.obj" % (base, key), "w").write("\n".join(out) + "\n")
        made += 1
print("variants written:", made)