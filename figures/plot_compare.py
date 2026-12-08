import csv
import re
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = "/home/ps6253/imgs799/runs/yolo/"
sets = [
    ("baseline (all scenes)", base + "corruption_results.csv"),
    ("varied, no augmentation", base + "corruption_results_varied.csv"),
    ("varied + augmentation", base + "corruption_results_aug.csv"),
]


def load(path):
    out = {}
    for r in csv.DictReader(open(path)):
        out.setdefault(r["condition"], []).append(float(r["map50"]))
    return out


def level(name):
    return float(re.sub(r"[^0-9.]", "", name))


data = [(label, load(path)) for label, path in sets]
conds = sorted(data[0][1], key=lambda c: (c.rstrip("0123456789."), level(c) if c != "clean" else 0))
print("%-10s" % "condition" + "".join("%26s" % label for label, _ in data))
for c in conds:
    print("%-10s" % c + "".join("%18.3f (n=%d)" % (st.mean(d[c]), len(d[c])) if c in d else "%26s" % "-" for _, d in data))

families = {"blur": "Gaussian blur sigma (px)", "noise": "Gaussian noise sigma (8-bit counts)", "gain": "Exposure gain", "gsd": "Coarser GSD factor"}
clean_x = {"blur": 0.0, "noise": 0.0, "gain": 1.0, "gsd": 1.0}
fig, axes = plt.subplots(2, 2, figsize=(10, 7.5))
for ax, (fam, xlabel) in zip(axes.ravel(), families.items()):
    names = [c for c in conds if c.startswith(fam)]
    for label, d in data:
        pts = []
        if "clean" in d:
            pts.append((clean_x[fam], st.mean(d["clean"]), st.stdev(d["clean"]) if len(d["clean"]) > 1 else 0.0))
        for n in names:
            if n in d:
                pts.append((level(n), st.mean(d[n]), st.stdev(d[n]) if len(d[n]) > 1 else 0.0))
        pts.sort()
        ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[p[2] for p in pts], marker="o", capsize=3, label=label)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("test mAP50 (mean, std over seeds)")
    ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.3)
axes[0, 0].legend(fontsize=8)
fig.tight_layout()
fig.savefig("corruption_compare.png", dpi=200)
print("written corruption_compare.png")