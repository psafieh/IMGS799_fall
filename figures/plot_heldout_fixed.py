import csv
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = "/home/ps6253/imgs799/runs/yolo/"
models = [("baseline (all scenes)", "heldout5_baseline.csv"), ("varied (54 scenes)", "heldout5_varied.csv"), ("varied + augmentation", "heldout5_aug.csv")]
order = ["ctrl", "glint_only", "psf_only", "glint_psf"]
labels = ["control", "glint only", "PSF only", "glint + PSF"]

fig, ax = plt.subplots(figsize=(8, 4.5))
width = 0.26
for k, (name, fname) in enumerate(models):
    rows = list(csv.DictReader(open(base + fname)))
    means, stds = [], []
    for cond in order:
        vals = [float(r["map50"]) for r in rows if r["condition"] == cond]
        means.append(st.mean(vals))
        stds.append(st.stdev(vals) if len(vals) > 1 else 0.0)
    xs = [i + (k - 1) * width for i in range(len(order))]
    ax.bar(xs, means, width, yerr=stds, capsize=3, label=name)
ax.set_xticks(range(len(order)))
ax.set_xticklabels(labels)
ax.set_ylabel("test mAP50 (mean, std over 3 seeds)")
ax.set_ylim(0, 1.05)
ax.grid(True, axis="y", alpha=0.3)
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3)
fig.tight_layout()
fig.savefig("/home/ps6253/imgs799/report/figures/heldout_compare_fixed.png", dpi=200, bbox_inches="tight")
print("written heldout_compare_fixed.png")