import re

FOLDERS = {
    "human": "humans",
    "human (old proxy)": "retired",
    "raft": "rafts",
    "vessel": "vessels",
    "flotation": "flotation",
    "debris": "debris",
    "wildlife": "wildlife",
    "buoy": "buoys",
    "rock": "rocks",
    "other": "misc",
}
BOATS = ("dinghy", "zodiac", "motorboat", "rescue_boat", "sailboat", "catamaran", "trimaran", "sport_trimaran", "boat")
DEBRIS = ("trash_item", "debris_mat", "pallet", "driftwood", "plank", "crate", "barrel")
WILDLIFE = ("seagull", "goose", "eagle", "seal", "otter", "bird_float", "seaweed")
OPTIONAL_RETIRE = {"raft", "boat"}


def category(name):
    n = name.lower()
    if re.match(r"h\d\d_", n):
        return "human"
    if n.startswith("person"):
        return "human (old proxy)"
    if "lifejacket" in n or "vest" in n or n.startswith("lifering"):
        return "flotation"
    if n.startswith("raft"):
        return "raft"
    if n.startswith(BOATS):
        return "vessel"
    if n.startswith(DEBRIS):
        return "debris"
    if n.startswith(WILDLIFE):
        return "wildlife"
    if n.startswith("buoy"):
        return "buoy"
    if n.startswith("rock"):
        return "rock"
    return "other"


def status(name):
    if category(name) == "human (old proxy)":
        return "retire"
    if name in OPTIONAL_RETIRE:
        return "optional retire"
    return "active"