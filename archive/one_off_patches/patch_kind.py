text = open("gen_dataset.py").read()
old = '"kind": kind, "objects": objects'
new = '"kind": ("n_hard" if (kind == "p" and not lines) else kind), "objects": objects'
if old not in text:
    raise SystemExit("line not found")
open("gen_dataset.py", "w").write(text.replace(old, new))
print("patched")