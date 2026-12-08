text = open("make_glist.py").read()
pairs = [
    ('"lifejacket": "vest,survivor,lifejacket"', '"lifejacket": "vest,flotation,lifejacket"'),
    ('"raft": "raft,survivor,raft_round"', '"raft": "raft,flotation,raft_round"'),
    ('"raft_rect": "raft,survivor,raft_rect"', '"raft_rect": "raft,flotation,raft_rect"'),
    ('"lifering": "lifering,survivor"', '"lifering": "lifering,flotation"'),
    ('return "raft,survivor," + model', 'return "raft,flotation," + model'),
]
done = 0
for old, new in pairs:
    if old in text:
        text = text.replace(old, new)
        done += 1
    else:
        print("not found:", old)
open("make_glist.py", "w").write(text)
print("replaced", done, "of", len(pairs))
