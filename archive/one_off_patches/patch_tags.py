import sys

text = open("make_glist.py").read()
if "TAGS = {" in text:
    sys.exit("already patched")

tags_block = '''TAGS = {
    "person_armsout": "person,survivor,person_armsout",
    "person_armsdown": "person,survivor,person_armsdown",
    "lifejacket": "vest,survivor,lifejacket",
    "raft": "raft,survivor,raft_round",
    "raft_rect": "raft,survivor,raft_rect",
    "lifering": "lifering,survivor",
    "plank_a": "debris,plank,plank_a",
    "plank_b": "debris,plank,plank_b",
    "plank_c": "debris,plank,plank_c",
    "crate": "debris,crate",
    "barrel": "debris,barrel",
    "boat": "boat,vessel",
    "rock_s": "rock,rock_s",
    "rock_m": "rock,rock_m",
    "rock_l": "rock,rock_l",
}

'''

old_tag = 'tags="{model}"'
old_args = 'name=row["name"].strip(), model=model, assigns=assigns, x=x, y=y,'
old_anchor = 'SEA_FLOOR = """'
for old in (old_tag, old_args, old_anchor):
    assert old in text, "pattern not found: " + old

text = text.replace(old_tag, 'tags="{tags}"')
text = text.replace(old_args, 'name=row["name"].strip(), model=model, tags=TAGS.get(model, model), assigns=assigns, x=x, y=y,')
text = text.replace(old_anchor, tags_block + old_anchor, 1)
open("make_glist.py", "w").write(text)
print("patched")
