#!/bin/tcsh
cd ~/imgs799/train
if (-e run_aug.lock) then
  echo "run_aug.lock exists, not launching"
  exit 1
endif
touch run_aug.lock
set dev = $1
foreach s (1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_aug.py --seed $s --name aug_seed$s --device $dev >& aug_s$s.log
end
rm -f run_aug.lock