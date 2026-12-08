import csv
import os
import shutil
import sys
import xml.dom.minidom

csv_path = sys.argv[1]
glist_path = sys.argv[2]
geo_dir = os.path.dirname(glist_path)

PERSON = [("person_skin", "person_skin"), ("person_lifejacket", "person_lifejacket"), ("person_clothing", "person_clothing")]
ASSIGNS = {
    "person_armsout": PERSON,
    "person_armsdown": PERSON,
    "lifejacket": [("lifejacket_float", "life_jacket"), ("lifejacket_float", "default")],
}

TAGS = {
    "person_armsout": "person,survivor,person_armsout",
    "person_armsdown": "person,survivor,person_armsdown",
    "lifejacket": "vest,flotation,lifejacket",
    "raft": "raft,flotation,raft_round",
    "raft_rect": "raft,flotation,raft_rect",
    "lifering": "lifering,flotation",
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

def tags_for(model):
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


SEA_FLOOR = """  <object>
    <basegeometry>
      <box>
        <matid>10</matid>
        <lowerextent><point><x>-2500</x><y>-2500</y><z>-1000.0</z></point></lowerextent>
        <upperextent><point><x>2500.0</x><y>2500</y><z>-100</z></point></upperextent>
      </box>
    </basegeometry>
    <staticinstance/>
  </object>
"""

OBJECT = """  <object name="{name}" tags="{tags}">
    <basegeometry>
      <obj swapyz="false">
        <filename>{model}.obj</filename>
{assigns}      </obj>
    </basegeometry>
    <staticinstance>
      <translation><point><x>{x}</x><y>{y}</y><z>{z}</z></point></translation>
      <rotation units="degrees" rotationorder="xyz">
        <cartesiantriple><x>0</x><y>0</y><z>{rot}</z></cartesiantriple>
      </rotation>
      <scale><cartesiantriple><x>{s}</x><y>{s}</y><z>{s}</z></cartesiantriple></scale>
    </staticinstance>
  </object>
"""

backup = glist_path + ".bak_gen"
if os.path.exists(glist_path) and not os.path.exists(backup):
    shutil.copy(glist_path, backup)

blocks = []
counts = {}
for row in csv.DictReader(open(csv_path)):
    model = row["model"].strip()
    if not os.path.exists(os.path.join(geo_dir, model + ".obj")):
        print("MISSING model, skipped:", row["name"], model)
        continue
    assigns = ""
    for mid, source in ASSIGNS.get(model, []):
        assigns += '        <assign id="%s">%s</assign>\n' % (mid, source)
    x = float(row["x"])
    y = float(row["y"])
    blocks.append(
        OBJECT.format(
            name=row["name"].strip(), model=model, tags=tags_for(model), assigns=assigns, x=x, y=y,
            z=float(row["z"]), rot=float(row["rot"]), s=float(row["scale"]),
        )
    )
    counts[model] = counts.get(model, 0) + 1
    image_row = 540 + 8 * x
    image_col = 960 - 8 * y
    inside = 0 <= image_row < 1080 and 0 <= image_col < 1920
    print("%-12s %-16s row %7.0f col %7.0f %s" % (row["name"], model, image_row, image_col, "" if inside else "OUTSIDE FRAME"))

text = "<geometrylist>\n\n" + SEA_FLOOR + "\n" + "\n".join(blocks) + "\n</geometrylist>\n"
xml.dom.minidom.parseString(text)
open(glist_path, "w").write(text)
print()
for model in sorted(counts):
    print(model, counts[model])
print("objects written:", sum(counts.values()))

