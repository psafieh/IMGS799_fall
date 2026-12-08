import csv
import os
import statistics as st

RESULTS = "/home/ps6253/imgs799/runs/yolo/results.csv"
RUNS = "/home/ps6253/imgs799/runs/yolo/"
OUT = "/home/ps6253/imgs799/report/tables/"
FULL = "full test, 205 boxes"
VARIED = "varied test, 131 boxes"
LABELS = [
    ("yolov8n_sz640", "YOLOv8n, 640 px (baseline)", FULL),
    ("yolov8s_sz640", "YOLOv8s, 640 px", FULL),
    ("yolov8n_sz1024", "YOLOv8n, 1024 px", FULL),
    ("frac10", "10% of scenes, patience 20", FULL),
    ("frac10_p100", "10% of scenes, patience 100", FULL),
    ("frac25", "25% of scenes", FULL),
    ("frac50", "50% of scenes", FULL),
    ("ablate_orange", "Orange vests only, 54 scenes", VARIED),
    ("ablate_varied", "Varied appearance, 54 scenes", VARIED),
    ("ablate_orange_p100", "Orange vests only, patience 100", VARIED),
    ("ablate_varied_p100", "Varied appearance, patience 100", VARIED),
]
known = {k: (label, tset) for k, label, tset in LABELS}

groups = {}
for r in csv.DictReader(open(RESULTS)):
    if r["name"] == "smoke":
        continue
    groups.setdefault(r["name"].rsplit("_seed", 1)[0], []).append(r)


def fmt(x):
    return "<0.001" if x < 0.0005 else "%.3f" % x


def ms(vals):
    s = st.stdev(vals) if len(vals) > 1 else 0.0
    return "%.3f +/- %s" % (st.mean(vals), fmt(s))


def epochs(name):
    path = RUNS + name + "/results.csv"
    if not os.path.exists(path):
        return None
    return sum(1 for _ in open(path)) - 1


order = [k for k, _, _ in LABELS if k in groups] + sorted(k for k in groups if k not in known)
header = ["Experiment", "Test set", "Seeds", "Precision", "Recall", "mAP50", "mAP50-95", "mAP50 per seed", "Epochs run", "Note"]
table = []
for key in order:
    rs = sorted(groups[key], key=lambda r: int(r["seed"]))
    label, tset = known.get(key, (key, "unspecified"))
    m50 = [float(r["test_map50"]) for r in rs]
    eps = [epochs(r["name"]) for r in rs]
    note = "large seed spread, quote per-seed values" if max(m50) - min(m50) > 0.2 else ""
    table.append([
        label, tset, str(len(rs)),
        ms([float(r["test_precision"]) for r in rs]),
        ms([float(r["test_recall"]) for r in rs]),
        ms(m50),
        ms([float(r["test_map50_95"]) for r in rs]),
        " / ".join("%.3f" % v for v in m50),
        " / ".join("?" if e is None else str(e) for e in eps),
        note,
    ])

os.makedirs(OUT, exist_ok=True)
with open(OUT + "summary_final.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(header)
    w.writerows(table)
with open(OUT + "summary_final.tsv", "w") as fh:
    fh.write("\t".join(header) + "\n")
    for row in table:
        fh.write("\t".join(row) + "\n")
widths = [max(len(str(x)) for x in col) for col in zip(header, *table)]
for row in [header] + table:
    print("  ".join(str(x).ljust(w) for x, w in zip(row, widths)))
print("written", OUT + "summary_final.csv", OUT + "summary_final.tsv")