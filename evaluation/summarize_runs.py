import csv
import statistics as st

rows = list(csv.DictReader(open("/home/ps6253/imgs799/runs/yolo/results.csv")))
groups = {}
for r in rows:
    if r["name"] == "smoke":
        continue
    key = (r["name"].rsplit("_seed", 1)[0])
    groups.setdefault(key, []).append(r)
for key, rs in sorted(groups.items()):
    print(key, "runs", len(rs))
    for col in ("test_precision", "test_recall", "test_map50", "test_map50_95"):
        vals = [float(r[col]) for r in rs]
        spread = st.stdev(vals) if len(vals) > 1 else 0.0
        print("  %-16s mean %.3f std %.3f" % (col, st.mean(vals), spread))