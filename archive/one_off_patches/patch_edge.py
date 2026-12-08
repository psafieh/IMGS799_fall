text = open("gen_dataset.py").read()
old = "    if r < 2 or c < 2 or r >= heights.shape[0] - 2 or c >= heights.shape[1] - 2:"
new = "    if r < 7 or c < 7 or r >= heights.shape[0] - 7 or c >= heights.shape[1] - 7:"
if old not in text:
    raise SystemExit("line not found")
open("gen_dataset.py", "w").write(text.replace(old, new))
print("edge patched")