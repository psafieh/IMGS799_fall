import argparse
import glob
import json
import os
import statistics as st

ap = argparse.ArgumentParser()
ap.add_argument("--other", required=True)
ap.add_argument("--base", default="/home/ps6253/imgs799/v2/heldout_ctrl/meta")
args = ap.parse_args()

mask, width, height, vis = [], [], [], []
for path in sorted(glob.glob(os.path.join(args.base, "*.json"))):
    other = os.path.join(args.other, os.path.basename(path))
    if not os.path.exists(other):
        continue
    a = {o["instance"]: o for o in json.load(open(path))["objects"] if o["class"] == "person"}
    b = {o["instance"]: o for o in json.load(open(other))["objects"] if o["class"] == "person"}
    for k, oa in a.items():
        ob = b.get(k)
        if ob is None or oa["mask_px"] == 0:
            continue
        wa, ha = oa["box"][2] - oa["box"][0], oa["box"][3] - oa["box"][1]
        wb, hb = ob["box"][2] - ob["box"][0], ob["box"][3] - ob["box"][1]
        mask.append(ob["mask_px"] / oa["mask_px"])
        width.append(wb / wa)
        height.append(hb / ha)
        vis.append(ob["visible_fraction"] - oa["visible_fraction"])
print("matched people", len(mask))
if mask:
    for name, vals in (("mask pixels", mask), ("box width", width), ("box height", height)):
        print("%-12s ratio other/ctrl: median %.3f  mean %.3f" % (name, st.median(vals), st.mean(vals)))
    print("visible fraction change: median %.3f  mean %.3f" % (st.median(vis), st.mean(vis)))