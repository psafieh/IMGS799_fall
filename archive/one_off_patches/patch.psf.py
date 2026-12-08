text = open("gen_dataset.py").read()
old1 = '    ap.add_argument("--size", type=int, default=256)\n'
new1 = old1 + '    ap.add_argument("--psf", type=float, default=0.0)\n'
old2 = '    sim["plugin_list"] = [{"name": "ChipMaker", "inputs": chip}]\n'
new2 = '    if args.psf > 0:\n        chip["camera"]["psf"] = {"width": args.psf}\n' + old2
if old1 not in text or old2 not in text:
    raise SystemExit("line not found")
text = text.replace(old1, new1).replace(old2, new2)
open("gen_dataset.py", "w").write(text)
print("patched")
