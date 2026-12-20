#!/bin/bash
# Stream A: homestead only. Reference side (built by the first display run), the removal check per version, #551, code check.
source "$(dirname "$0")/common.sh"; S=$OUT/status_A; mkdir -p $OUT; echo "start $(git -C $CODE rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
g=homestead
for m in ${V7//,/ }; do
  step $S "disp $g $m" $OUT/disp_${g}_$m.log $G -m lgref.bench.v22_display run --split dev --games $g --methods $m --cache $CACHE --out $OUT/disp_${g}_$m.json || exit 1
  step $S "codecheck $g after $m" $OUT/codecheck_${g}_$m.log python3 $F/cache_compare.py $CACHE $g || { echo "STOPPED: code-check difference" >> $S; exit 1; }
done
step $S "egc $g" $OUT/egc_$g.log $G -m lgref.bench.equal_count --game $g --methods $V7 --focus lgref_v23_c3f12i --cache $CACHE --out $OUT/egc_$g.json || exit 1
step $S "codecheck $g after egc" $OUT/codecheck_${g}_egc.log python3 $F/cache_compare.py $CACHE $g || { echo "STOPPED: code-check difference" >> $S; exit 1; }
echo ALLDONE >> $S
