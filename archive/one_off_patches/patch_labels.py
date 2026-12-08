path = "/home/ps6253/imgs799/train/summarize_final.py"
text = open(path).read()
anchor = '    ("ablate_varied", "Varied appearance, 54 scenes", VARIED),\n'
add = (
    '    ("ablate_orange_p100", "Orange vests only, patience 100", VARIED),\n'
    '    ("ablate_varied_p100", "Varied appearance, patience 100", VARIED),\n'
)
if anchor not in text:
    raise SystemExit("anchor not found")
if "ablate_orange_p100" in text:
    raise SystemExit("already patched")
open(path, "w").write(text.replace(anchor, anchor + add))
print("patched")