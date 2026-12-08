import csv
import re
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

path = "/home/ps6253/imgs799/runs/yolo/corruption_results.csv"
rows = list(csv.DictReader(open(path)))
conds = {}
for r in rows:
    conds.setdefault(r["condition"], []).append(r)


def stat(cond, col):
    vals = [float(r[col]) for r in conds[cond]]
    return st.mean(vals), (st.stdev(vals) if len(vals) > 1 else 0.0)


def level(name):
    return float(re.sub(r"[^0-9.]", "", name))


families = {
    "blur": ("Gaussian blur sigma (px)", [c for c in conds if c.startswith("blur")]),
    "noise": ("Gaussian noise sigma (8-bit counts)", [c for c in conds if c.startswith("noise")]),
    "gain": ("Exposure gain", [c for c in conds if c.startswith("gain")]),
    "gsd": ("Coarser GSD factor", [c for c in conds if c.startswith("gsd")]),
}
order = ["clean"] + [c for fam in ("blur", "noise", "gain", "gsd") for c in sorted(families[fam][1], key=level)]
print("%-10s %7s %7s %7s %7s %7s" % ("condition", "prec", "recall", "map50", "std", "map5095"))
for c in order:
    print("%-10s %7.3f %7.3f %7.3f %7.3f %7.3f" % (c, stat(c, "precision")[0], stat(c, "recall")[0], stat(c, "map50")[0], stat(c, "map50")[1], stat(c, "map50_95")[0]))

clean = stat("clean", "map50")
clean_x = {"blur": 0.0, "noise": 0.0, "gain": 1.0, "gsd": 1.0}
fig, axes = plt.subplots(2, 2, figsize=(9, 7))
for ax, (fam, (label, names)) in zip(axes.ravel(), families.items()):
    pts = [(clean_x[fam], clean[0], clean[1])]
    for n in names:
        m, s = stat(n, "map50")
        pts.append((level(n), m, s))
    pts.sort()
    ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[p[2] for p in pts], marker="o", capsize=3)
    for n in names + ["clean"]:
        x = clean_x[fam] if n == "clean" else level(n)
        for r in conds[n]:
            ax.plot(x, float(r["map50"]), "k.", alpha=0.4)
    ax.set_xlabel(label)
    ax.set_ylabel("test mAP50 (mean, std over 3 seeds)")
    ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig("corruption_curves.png", dpi=200)
print("written corruption_curves.png")