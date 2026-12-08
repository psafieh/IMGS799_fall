text = open("gen_dataset.py").read()
old = '    if args.psf > 0:\n        chip["camera"]["psf"] = {"width": args.psf}\n'
new = '    if args.psf > 0 and not nowater:\n        chip["camera"]["psf"] = {"width": args.psf}\n'
if old not in text:
    raise SystemExit("line not found")
open("gen_dataset.py", "w").write(text.replace(old, new))
print("patched")