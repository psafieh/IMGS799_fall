#!/bin/tcsh
cd ~/imgs799/train
if (-e run_night.lock) then
  echo "run_night.lock exists, not launching"
  exit 1
endif
touch run_night.lock
set dev = $1
foreach s (0 1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --data ~/imgs799/datasets/frac10_s$s/dataset.yaml --name frac10_p100_seed$s --seed $s --device $dev --batch 32 --patience 100 >& night_frac10_$s.log
end
foreach s (0 1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --model yolov8s.pt --seed $s --device $dev --batch 32 >& night_s_$s.log
end
foreach s (0 1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --imgsz 1024 --seed $s --device $dev --batch 16 >& night_1024_$s.log
end
rm -f run_night.lock
