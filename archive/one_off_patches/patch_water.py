text = open("gen_dataset.py").read()
old = "    return float(np.median(heights[r - 2:r + 3, c - 2:c + 3]))"
new = "    return float(np.percentile(heights[r - 6:r + 7, c - 6:c + 7], 80))"
if old not in text:
    raise SystemExit("line not found")
open("gen_dataset.py", "w").write(text.replace(old, new))
print("patched")