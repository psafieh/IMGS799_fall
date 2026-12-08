text = open("label_overview.py").read()
old = '    "survivor": ((255, 40, 40), [6, 7, 8, 9, 11] + list(range(15, 30))),\n'
new = ('    "person": ((255, 40, 40), [6, 7, 8] + list(range(15, 30))),\n'
       '    "flotation": ((0, 220, 220), [9, 11]),\n')
if old not in text:
    raise SystemExit("line not found")
open("label_overview.py", "w").write(text.replace(old, new))
print("patched")
