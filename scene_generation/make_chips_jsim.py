import json
import sys

base_path, out_path, mode, basename, count = sys.argv[1:6]

truth = [
    "scene_x", "scene_y", "scene_z", "material_index", "geometry_index",
    "instance_index", "scene_index",
    "tag_abundance::person", "tag_abundance::vest", "tag_abundance::raft",
    "tag_abundance::lifering", "tag_abundance::debris", "tag_abundance::boat",
    "tag_abundance::rock",
]

chip = {
    "camera": {
        "channellist": [
            {"name": "Red", "minimum": 0.6, "maximum": 0.7},
            {"name": "Green", "minimum": 0.5, "maximum": 0.6},
            {"name": "Blue", "minimum": 0.4, "maximum": 0.5},
        ],
        "gsd_range": {"minimum": 0.125, "maximum": 0.125},
        "image_filename": {"basename": basename, "extension": "img"},
        "image_size": {"x": 256, "y": 256},
        "readout": {"integration_time": 0.01},
        "truth": truth,
    },
    "setup": {
        "count": int(count),
        "options": ["make_meta"],
        "random_seed": 1,
        "report_filename": basename + "_log.csv",
        "target_tags": ["survivor", "debris"],
    },
    "source": {
        "azimuth_range": {"minimum": 0, "maximum": 360},
        "zenith_range": {"minimum": 20, "maximum": 50},
    },
    "time_range": {"minimum": 0, "maximum": 0},
    "view": {
        "azimuth_range": {"minimum": 0, "maximum": 360},
        "distance_range": {"minimum": 500, "maximum": 500},
        "offset_range": {"minimum": 0, "maximum": 3},
        "zenith_range": {"minimum": 0, "maximum": 10},
    },
}

sim = json.load(open(base_path))[0]
sim["plugin_list"] = [{"name": "ChipMaker", "inputs": chip}]
if mode == "nowater":
    sim["medium_list"] = []
json.dump([sim], open(out_path, "w"), indent=2)
print("written", out_path, "medium entries:", len(sim.get("medium_list", [])))
