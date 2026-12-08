import sys

text = open("make_glist.py").read()
if "def tags_for" in text:
    sys.exit("already extended")

func = '''def tags_for(model):
    if model in TAGS:
        return TAGS[model]
    if model.startswith("H") and model[1:3].isdigit():
        return "person,survivor," + model
    if model.startswith("raft"):
        return "raft,flotation," + model
    boats = ("dinghy", "zodiac", "motorboat", "rescue_boat", "sailboat", "catamaran", "trimaran", "sport_trimaran")
    if model.startswith(boats):
        return "boat,vessel," + model
    if model.startswith("trash_item"):
        return "debris,trash," + model
    if model.startswith("debris_mat"):
        return "debris,mat," + model
    if model.startswith("pallet"):
        return "debris,pallet," + model
    if model.startswith("driftwood"):
        return "debris,driftwood," + model
    if model.startswith(("seagull", "goose", "eagle", "bird_float")):
        return "wildlife,bird," + model
    if model.startswith("seaweed"):
        return "wildlife,seaweed," + model
    if model in ("seal", "otter"):
        return "wildlife,mammal," + model
    if model.startswith("buoy"):
        return "buoy," + model
    return model


'''
old_call = "TAGS.get(model, model)"
anchor = 'SEA_FLOOR = """'
assert old_call in text, "tag call not found, run patch_tags.py first"
assert anchor in text, "anchor not found"
text = text.replace(old_call, "tags_for(model)")
text = text.replace(anchor, func + anchor, 1)
open("make_glist.py", "w").write(text)
print("extended")
