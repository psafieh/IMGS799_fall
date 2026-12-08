#!/bin/tcsh
cd ~/imgs799/train
if (-e run_p100.lock) then
  echo "run_p100.lock exists, not launching"
  exit 1
endif
touch run_p100.lock
set dev = $1
foreach s (0 1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --data ~/imgs799/datasets/ablate_orange/dataset.yaml --name ablate_orange_p100_seed$s --seed $s --device $dev --batch 32 --patience 100 >& orange_p100_$s.log
end
foreach s (0 1 2)
  env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --data ~/imgs799/datasets/ablate_varied/dataset.yaml --name ablate_varied_p100_seed$s --seed $s --device $dev --batch 32 --patience 100 >& varied_p100_$s.log
end
rm -f run_p100.lock