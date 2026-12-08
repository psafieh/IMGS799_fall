import argparse
import csv
import glob
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib

import numpy as np

from hdrio import load

CLASSES = ["person", "flotation", "vessel", "debris", "wildlife", "buoy", "rock"]
GROUP_CLASS = {"person": "person", "raft": "flotation", "flotation": "flotation", "vessel": "vessel", "debris": "debris", "seaweed": "wildlife", "wildlife": "wildlife", "buoy": "buoy", "rock": "rock"}
GROUP_WEIGHTS = {"raft": 0.12, "flotation": 0.06, "vessel": 0.10, "debris": 0.34, "seaweed": 0.18, "wildlife": 0.10, "buoy": 0.05, "rock": 0.05}
EXCLUDE = {"sub", "raft", "boat", "person_armsout", "person_armsdown"}
ANCHORS = ("raft", "debris", "flotation", "vessel")


def load_registry(path):
    rules = []
    for row in csv.DictReader(open(path)):
        rules.append((re.compile(row["pattern"]), row["group"], float(row["z_lo"]), float(row["z_hi"]), float(row["smin"]), float(row["smax"])))
    return rules


def build_pool(rules):
    pool = {}
    skipped = []
    for path in sorted(glob.glob("geometry/*.obj")):
        name = os.path.splitext(os.path.basename(path))[0]
        if name in EXCLUDE:
            continue
        for rx, group, zlo, zhi, smin, smax in rules:
            if rx.match(name):
                pool[name] = (group, zlo, zhi, smin, smax)
                break
        else:
            skipped.append(name)
    return pool, skipped


def load_radii(path="inventory.csv"):
    radii = {}
    if os.path.exists(path):
        for row in csv.DictReader(open(path)):
            radii[row["name"]] = 0.5 * max(float(row["x"]), float(row["y"]))
    return radii


def water_at(heights, x, y):
    if heights is None:
        return 0.0
    r = int(round(540 + 8 * x))
    c = int(round(960 - 8 * y))
    if r < 7 or c < 7 or r >= heights.shape[0] - 7 or c >= heights.shape[1] - 7:
        return 0.0
    return float(np.percentile(heights[r - 6:r + 7, c - 6:c + 7], 80))


def make_scene(rng, pool, by_group, radii, heights, args):
    n_person = rng.choices([0, 1, 2, 3, 4], [0.2, 0.35, 0.25, 0.12, 0.08])[0]
    n_other = rng.randint(15, 40)
    groups = [g for g in GROUP_WEIGHTS if by_group.get(g)]
    weights = [GROUP_WEIGHTS[g] for g in groups]
    placed = []
    rows = []

    def attempt(model, anchor):
        group, zlo, zhi, smin, smax = pool[model]
        s = rng.uniform(smin, smax)
        r = radii.get(model, 2.0) * s
        air = zlo >= 10.0
        for _ in range(60):
            if anchor is None:
                x = rng.uniform(-args.xr, args.xr)
                y = rng.uniform(-args.yr, args.yr)
            else:
                ang = rng.uniform(0.0, 2.0 * math.pi)
                d = anchor[2] + r + rng.uniform(0.5, 4.0)
                x = anchor[0] + d * math.cos(ang)
                y = anchor[1] + d * math.sin(ang)
                if abs(x) > args.xr or abs(y) > args.yr:
                    continue
            if not air and any(math.hypot(x - px, y - py) < r + pr + 1.0 for px, py, pr, pg in placed):
                continue
            z = rng.uniform(zlo, zhi) if air else water_at(heights, x, y) + rng.uniform(zlo, zhi)
            if not air:
                placed.append((x, y, r, group))
            return {"model": model, "group": group, "x": round(x, 2), "y": round(y, 2), "rot": round(rng.uniform(0, 360), 1), "scale": round(s, 3), "z": round(z, 3)}
        return None

    for _ in range(n_other):
        group = rng.choices(groups, weights)[0]
        row = attempt(rng.choice(by_group[group]), None)
        if row:
            rows.append(row)
    anchors = [p for p in placed if p[3] in ANCHORS]
    for _ in range(n_person):
        anchor = rng.choice(anchors) if anchors and rng.random() < args.near else None
        row = attempt(rng.choice(by_group["person"]), anchor)
        if row:
            rows.append(row)
    return rows


def write_csv(rows, path):
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["name", "model", "x", "y", "rot", "scale", "z"])
        for r in rows:
            wr.writerow([r["name"], r["model"], r["x"], r["y"], r["rot"], r["scale"], r["z"]])


def run(cmd, log):
    with open(log, "a") as fh:
        fh.write("$ " + " ".join(cmd) + "\n")
        fh.flush()
        return subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode


def write_jsim(base, out, nowater, basename, count, seed, tags, classes, args):
    sim = json.load(open(base))[0]
    truth = ["scene_x", "scene_y", "scene_z", "material_index", "geometry_index", "instance_index", "scene_index"] + ["tag_abundance::" + c for c in classes]
    chip = {
        "camera": {
            "channellist": [
                {"name": "Red", "minimum": 0.6, "maximum": 0.7},
                {"name": "Green", "minimum": 0.5, "maximum": 0.6},
                {"name": "Blue", "minimum": 0.4, "maximum": 0.5},
            ],
            "gsd_range": {"minimum": args.gsd[0], "maximum": args.gsd[1]},
            "image_filename": {"basename": basename, "extension": "img"},
            "image_size": {"x": args.size, "y": args.size},
            "readout": {"integration_time": 0.01},
            "truth": truth,
        },
        "setup": {"count": count, "options": ["make_meta"], "random_seed": seed, "report_filename": basename + "_log.csv", "target_tags": tags},
        "source": {"azimuth_range": {"minimum": 0, "maximum": 360}, "zenith_range": {"minimum": 20, "maximum": 50}},
        "time_range": {"minimum": 0, "maximum": 0},
        "view": {
            "azimuth_range": {"minimum": 0, "maximum": 360},
            "distance_range": {"minimum": 500, "maximum": 500},
            "offset_range": {"minimum": 0, "maximum": 10},
            "zenith_range": {"minimum": 0, "maximum": 10},
        },
    }
    if args.psf > 0 and not nowater:
        chip["camera"]["psf"] = {"width": args.psf}
    sim["plugin_list"] = [{"name": "ChipMaker", "inputs": chip}]
    if nowater:
        sim["medium_list"] = []
    json.dump([sim], open(out, "w"), indent=2)


def band(cube, names, key):
    for i, n in enumerate(names):
        if key in n:
            return cube[i]
    return None


def process_chip(wpath, mpath, classes, args, label_classes):
    wc, wn = load(wpath)
    mc, mn = load(mpath)
    colors = [wc[[i for i, n in enumerate(wn) if n.startswith(c)][0]] for c in ("red", "green", "blue")]
    rgb = np.nan_to_num(np.stack(colors, axis=-1))
    rgb8 = (255.0 * np.clip(rgb / args.white, 0, 1) ** (1.0 / args.gamma)).astype(np.uint8)
    m_inst = np.nan_to_num(band(mc, mn, "instance index"), nan=-9999.0)
    w_inst = np.nan_to_num(band(wc, wn, "instance index"), nan=-9999.0)
    values, counts = np.unique(m_inst, return_counts=True)
    background = values[np.argmax(counts)]
    ab = {}
    for c in classes:
        b = band(mc, mn, "tag '%s' abundance" % c)
        if b is not None:
            ab[c] = np.nan_to_num(b)
    objects = []
    for v in values:
        if v == background or not ab:
            continue
        sel = m_inst == v
        n_mask = int(sel.sum())
        n_vis = int((w_inst[sel] == v).sum())
        scores = {c: float(ab[c][sel].sum()) for c in ab}
        cls = max(scores, key=scores.get)
        if scores[cls] <= 0:
            continue
        ys, xs = np.where(sel)
        frac = n_vis / n_mask
        labeled = cls in label_classes and frac >= args.min_vis and n_mask >= args.min_px
        objects.append({"instance": float(v), "class": cls, "mask_px": n_mask, "visible_px": n_vis, "visible_fraction": round(frac, 3), "box": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], "labeled": labeled})
    return rgb8, objects


def yolo_lines(objects, label_classes, pad, w, h):
    lines = []
    for o in objects:
        if not o["labeled"]:
            continue
        x0 = max(o["box"][0] - pad, 0)
        y0 = max(o["box"][1] - pad, 0)
        x1 = min(o["box"][2] + pad, w)
        y1 = min(o["box"][3] + pad, h)
        lines.append("%d %.6f %.6f %.6f %.6f" % (label_classes.index(o["class"]), (x0 + x1) / 2 / w, (y0 + y1) / 2 / h, (x1 - x0) / w, (y1 - y0) / h))
    return lines


def write_png(path, rgb8):
    h, w, _ = rgb8.shape

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + np.ascontiguousarray(rgb8[r]).tobytes() for r in range(h))
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


def overlay(rgb8, objects, pad, scale=3):
    img = np.repeat(np.repeat(rgb8, scale, axis=0), scale, axis=1).copy()
    for o in objects:
        x0 = max(o["box"][0] - pad, 0) * scale
        y0 = max(o["box"][1] - pad, 0) * scale
        x1 = min(o["box"][2] + pad, rgb8.shape[1]) * scale
        y1 = min(o["box"][3] + pad, rgb8.shape[0]) * scale
        color = (0, 255, 0) if o["labeled"] else (120, 120, 120)
        img[y0:y1, x0:x0 + 1] = color
        img[y0:y1, x1 - 1:x1] = color
        img[y0:y0 + 1, x0:x1] = color
        img[y1 - 1:y1, x0:x1] = color
    return img


def split_of(i, seed):
    r = random.Random(seed * 7919 + i).random()
    return "train" if r < 0.7 else ("val" if r < 0.85 else "test")


def do_scene(i, ctx):
    args = ctx["args"]
    out = args.out
    sid = "s%04d" % i
    done = os.path.join(out, "scenes", sid + ".done")
    if os.path.exists(done):
        return None
    t0 = time.time()
    rng = random.Random(args.seed * 100000 + i)
    rows = make_scene(rng, ctx["pool"], ctx["by_group"], ctx["radii"], ctx["heights"], args)
    for k, r in enumerate(rows):
        r["name"] = "%s_%02d" % (r["group"], k)
    csv_path = os.path.join(out, "scenes", sid + "_objects.csv")
    write_csv(rows, csv_path)
    log = os.path.join(out, "logs", sid + ".log")
    open(log, "w").close()
    if run(["python3", "make_glist.py", csv_path, "geometry/demo.glist"], log) != 0:
        return {"scene": sid, "failed": "make_glist"}
    if run(["scene2hdf", "demo.scene"], log) != 0:
        return {"scene": sid, "failed": "scene2hdf"}
    n_person = sum(1 for r in rows if r["group"] == "person")
    present = sorted({GROUP_CLASS[r["group"]] for r in rows}, key=CLASSES.index)
    plans = []
    if n_person > 0:
        plans.append(("p", ["survivor"], min(8, 2 * n_person + 2)))
    neg_tags = [c for c in present if c != "person"]
    if neg_tags:
        plans.append(("n", neg_tags, 4 if n_person > 0 else 6))
    split = split_of(i, args.seed)
    stats = {"scene": sid, "split": split, "objects": len(rows), "persons": n_person, "chips": 0, "pos_chips": 0, "pos_with_label": 0, "boxes": 0}
    for kind, tags, count in plans:
        base = sid + kind
        seed = args.seed * 1000003 + i * 10 + (0 if kind == "p" else 1)
        for tag, nowater in (("w", False), ("m", True)):
            jsim = "tmp_%s%s.jsim" % (base, tag)
            write_jsim(args.base, jsim, nowater, base + tag, count, seed, tags, present, args)
            run(["dirsig5", jsim], log)
        log_rows = []
        if os.path.exists(base + "w_log.csv"):
            log_rows = [ln.strip() for ln in open(base + "w_log.csv") if ln.strip() and not ln.startswith("#")]
        for idx in range(count):
            wp = "%sw%d.img" % (base, idx)
            mp = "%sm%d.img" % (base, idx)
            if not (os.path.exists(wp) and os.path.exists(mp)):
                continue
            rgb8, objects = process_chip(wp, mp, present, args, label_classes_of(args))
            name = "%s_%s%02d" % (sid, kind, idx)
            h, w, _ = rgb8.shape
            lines = yolo_lines(objects, label_classes_of(args), args.pad, w, h)
            write_png(os.path.join(out, "images", split, name + ".png"), rgb8)
            open(os.path.join(out, "labels", split, name + ".txt"), "w").write("\n".join(lines) + ("\n" if lines else ""))
            meta = {"chip": name, "scene": sid, "split": split, "kind": ("n_hard" if (kind == "p" and not lines) else kind), "objects": objects, "log_row": log_rows[idx] if idx < len(log_rows) else ""}
            json.dump(meta, open(os.path.join(out, "meta", name + ".json"), "w"), indent=1)
            if len(os.listdir(os.path.join(out, "overlays"))) < args.overlays:
                write_png(os.path.join(out, "overlays", name + ".png"), overlay(rgb8, objects, args.pad))
            stats["chips"] += 1
            stats["boxes"] += len(lines)
            if kind == "p":
                stats["pos_chips"] += 1
                stats["pos_with_label"] += 1 if lines else 0
        for tag in ("w", "m"):
            for p in glob.glob(base + tag + "*"):
                if p.endswith("_log.csv"):
                    shutil.move(p, os.path.join(out, "logs", os.path.basename(p)))
                elif not args.keep_raw:
                    os.remove(p)
            if not args.keep_raw and os.path.exists("tmp_%s%s.jsim" % (base, tag)):
                os.remove("tmp_%s%s.jsim" % (base, tag))
    stats["seconds"] = round(time.time() - t0, 1)
    json.dump(stats, open(done, "w"))
    return stats


def label_classes_of(args):
    return CLASSES if args.classes == "all" else args.classes.split(",")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dataset_v1")
    ap.add_argument("--scenes", type=int, default=2)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--heights", default="")
    ap.add_argument("--registry", default="registry.csv")
    ap.add_argument("--base", default="v2_full.jsim")
    ap.add_argument("--gsd", type=float, nargs=2, default=[0.11, 0.14])
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--psf", type=float, default=0.0)
    ap.add_argument("--white", type=float, default=0.35)
    ap.add_argument("--gamma", type=float, default=2.2)
    ap.add_argument("--min-vis", dest="min_vis", type=float, default=0.25)
    ap.add_argument("--min-px", dest="min_px", type=int, default=4)
    ap.add_argument("--pad", type=int, default=1)
    ap.add_argument("--classes", default="person")
    ap.add_argument("--xr", type=float, default=60.0)
    ap.add_argument("--yr", type=float, default=110.0)
    ap.add_argument("--near", type=float, default=0.35)
    ap.add_argument("--overlays", type=int, default=24)
    ap.add_argument("--keep-raw", dest="keep_raw", action="store_true")
    args = ap.parse_args()
    for tool in ("dirsig5", "scene2hdf"):
        if shutil.which(tool) is None:
            sys.exit("missing " + tool + ", set the DIRSIG path first")
    for sub in ("images/train", "images/val", "images/test", "labels/train", "labels/val", "labels/test", "meta", "overlays", "scenes", "logs"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    pool, skipped = build_pool(load_registry(args.registry))
    by_group = {}
    for m, v in pool.items():
        by_group.setdefault(v[0], []).append(m)
    print("models in pool:", len(pool), "groups:", {g: len(v) for g, v in sorted(by_group.items())})
    print("not matched by the registry:", skipped)
    ctx = {"args": args, "pool": pool, "by_group": by_group, "radii": load_radii(), "heights": np.load(args.heights) if args.heights else None}
    with open(os.path.join(args.out, "dataset.yaml"), "w") as fh:
        fh.write("path: %s\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n" % os.path.abspath(args.out))
        for k, c in enumerate(label_classes_of(args)):
            fh.write("  %d: %s\n" % (k, c))
    stats_path = os.path.join(args.out, "stats.csv")
    new = not os.path.exists(stats_path)
    totals = {"chips": 0, "pos_chips": 0, "pos_with_label": 0, "boxes": 0}
    for i in range(args.start, args.start + args.scenes):
        res = do_scene(i, ctx)
        if res is None:
            continue
        if "failed" in res:
            print("scene", res["scene"], "failed at", res["failed"])
            continue
        with open(stats_path, "a", newline="") as fh:
            wr = csv.writer(fh)
            if new:
                wr.writerow(["scene", "split", "seconds", "objects", "persons", "chips", "pos_chips", "pos_with_label", "boxes"])
                new = False
            wr.writerow([res["scene"], res["split"], res["seconds"], res["objects"], res["persons"], res["chips"], res["pos_chips"], res["pos_with_label"], res["boxes"]])
        for k in totals:
            totals[k] += res[k]
        print("%s %s %6.0f s  objects %d persons %d chips %d labeled boxes %d" % (res["scene"], res["split"], res["seconds"], res["objects"], res["persons"], res["chips"], res["boxes"]))
    print("this run:", totals)


main()