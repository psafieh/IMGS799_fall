#!/bin/tcsh
cd ~/imgs799/train
if (-e run_frac.lock) then
  echo "run_frac.lock exists, not launching"
  exit 1
endif
touch run_frac.lock
set dev = $1
foreach f (10 25 50)
  foreach s (0 1 2)
    set frac = `echo $f | awk '{printf "%.2f", $1/100}'`
    env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python build_fraction.py --frac $frac --seed $s --dst ~/imgs799/datasets/frac${f}_s$s >& build_frac${f}_$s.log
    env PYTHONNOUSERSITE=1 ~/envs/yolo/bin/python -u train_yolo.py --data ~/imgs799/datasets/frac${f}_s$s/dataset.yaml --name frac${f}_seed$s --seed $s --device $dev --batch 32 >& frac${f}_$s.log
  end
end
rm -f run_frac.lock