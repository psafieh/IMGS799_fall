#!/bin/tcsh
cd ~/imgs799/train
if (-e run_rest.lock) then
  echo "run_rest.lock exists, not launching"
  exit 1
endif
touch run_rest.lock
foreach s (1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --data ~/imgs799/datasets/ablate_varied/dataset.yaml --name ablate_varied_seed$s --seed $s --device 2 --batch 32 >& ablate_v$s.log
end
rm -f run_rest.lock