text = open("plot_corruptions.py").read()
old = "    ax.set_xlabel(label)\n"
new = (
    "    for n in names + [\"clean\"]:\n"
    "        x = clean_x[fam] if n == \"clean\" else level(n)\n"
    "        for r in conds[n]:\n"
    "            ax.plot(x, float(r[\"map50\"]), \"k.\", alpha=0.4)\n"
    "    ax.set_xlabel(label)\n"
)
if old not in text:
    raise SystemExit("line not found")
open("plot_corruptions.py", "w").write(text.replace(old, new, 1))
print("patched")