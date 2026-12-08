import csv

path = "/home/ps6253/imgs799/runs/yolo/results.csv"
rows = list(csv.reader(open(path)))
seen = set()
kept = []
dropped = []
for row in rows:
    key = row[0]
    if key in seen:
        dropped.append(key)
        continue
    seen.add(key)
    kept.append(row)
with open(path, "w", newline="") as fh:
    csv.writer(fh).writerows(kept)
print("kept", len(kept), "dropped", dropped)