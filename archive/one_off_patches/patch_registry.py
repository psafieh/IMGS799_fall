rows = open("registry.csv").read().splitlines()
out = []
for line in rows:
    parts = line.split(",")
    key = parts[0]
    if key in ("^H06_", "^H08_", "^H15_"):
        parts[2] = parts[3] = "-0.35"
    elif key in ("^H09_", "^H10_"):
        parts[2] = parts[3] = "-0.3"
    elif key == "^H\\d\\d_":
        parts[2] = parts[3] = "0.03"
    out.append(",".join(parts))
open("registry.csv", "w").write("\n".join(out) + "\n")
print("\n".join(l for l in out if l.startswith("^H")))