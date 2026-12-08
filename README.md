# Synthetic Maritime SAR Survivor Detection with DIRSIG5

Code for the IMGS-799 final report: a labeled synthetic maritime survivor dataset built with DIRSIG5 and the ChipMaker plugin, evaluated with YOLOv8n.

Rochester Institute of Technology, M.S. Imaging Science. Advisor: Dr. Dimah Dera.

## Repository layout

| Folder | Contents |
|---|---|
| `scene_generation` | Scene CSV and glist generation, dataset generation, chip configuration, asset sheet rendering, label utilities |
| `asset_library` | Mesh registry, material and tag scripts, person variants, and asset verification scripts |
| `dirsig_config` | DIRSIG jsim, platform, motion, and task files |
| `training` | YOLO training scripts, data-fraction and ablation dataset builders, launch scripts |
| `evaluation` | Weight evaluation, post-hoc corruption generation and evaluation, failure analysis, label checks, result summaries |
| `figures` | Scripts that produce the report figures |
| `archive` | Superseded scripts, one-off patches, and temporary render configurations kept for reference |

## Pipeline

1. A scene CSV (`name,model,x,y,rot,scale,z`) is converted to a DIRSIG glist and scene with `make_glist.py` and `scene2hdf`.
2. DIRSIG5 renders each scene twice with the same configuration and seed: a water pass and a water-free mask pass.
3. ChipMaker produces chips. Labels come from the mask pass: first-hit truth, visible fraction against the water pass, box from the mask extent, labeled if the visible fraction is at least 0.25 and the mask is at least 4 pixels. A sensor point spread function is applied to the water pass only.
4. The dataset is split by scene (0.70, 0.15, 0.15) and used to train YOLOv8n with `train_yolo.py` and `train_aug.py`.
5. Evaluation covers the test split, post-hoc corruptions, and held-out renders with sun glint and a point spread function.

## Requirements

- DIRSIG5 Alliance Edition with the ChipMaker plugin (not included).
- Python 3 with NumPy and Pillow for the data and figure scripts.
- Ultralytics and PyTorch for training and evaluation.

## Data and weights

Rendered imagery, datasets, and trained weights are not included. Paths in the scripts point to the RIT CIS and bayes-ml2 servers and must be edited for another environment.

## Ground-truth check

`gt_box_agreement.py` compares box labels from two annotation sets by IoU, centre displacement, and width and height ratio:

```
python3 gt_box_agreement.py --ref <reference dataset> --test <dataset A> <dataset B> --names A B --out agreement.csv
```