#!/bin/bash
# One stream: stream.sh NAME SPLIT GAME... Each game's stages come from lgref.bench.run_stages (#644):
# removal (7 versions, validity inside) and #551, Experiment 1 where targeted variants exist, invariance with the
# game's own methods (six versions on Monopoly), Experiment 2 (30 seeds) and the snapshot.
source "$(dirname "$0")/common.sh"; NAME=$1 SPLIT=$2; shift 2
S=$OUT/status_$NAME; mkdir -p $OUT; check_start
echo "start $NAME $(git -C $CODE rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
STAGES=$(cd $CODE && ./.venv/bin/python -m lgref.bench.run_stages --split $SPLIT) || exit 1
for g in "$@"; do
  line=$(echo "$STAGES" | grep "^$g ") || { echo "$g is not in the $SPLIT split" >> $S; exit 1; }
  for st in ${line#$g }; do
    case $st in
      removal) for m in ${V7//,/ }; do
          step $S "disp $g $m" $OUT/disp_${g}_$m.log $G -m lgref.bench.v22_display run --split $SPLIT --games $g --methods $m --cache $CACHE --out $OUT/disp_${g}_$m.json || exit 1
        done ;;
      equal_count) step $S "egc $g" $OUT/egc_$g.log $G -m lgref.bench.equal_count --game $g --methods $V7 --focus lgref_v23 --cache $CACHE --out $OUT/egc_$g.json || exit 1 ;;
      experiment1) for m in $EXP1_M; do
          step $S "exp1 $g $m" $OUT/exp1_${g}_$m.log $G -m lgref.bench.experiments interventions --split $SPLIT --games $g --methods $m --dedupe --workers 2 --out $OUT/exp1_${g}_$m.json || exit 1
        done ;;
      invariance:*) step $S "inv $g" $OUT/inv_$g.log $G -m lgref.bench.experiments invariance --split $SPLIT --games $g --methods ${st#invariance:} --seeds 5 --rewrites $ALL --out $OUT/inv_$g.json || exit 1 ;;
      experiment2) step $S "exp2 $g" $OUT/exp2_$g.log $G -m lgref.bench.experiments groupings --split $SPLIT --games $g --methods $EXP2_M --seeds 30 --out $OUT/exp2_$g.json || exit 1 ;;
      snapshot) step $S "snap $g" $OUT/snap_$g.log $G -m lgref.bench.v23_snapshot --split $SPLIT --games $g --out $OUT/snap_$g.json || exit 1 ;;
      *) echo "unknown stage $st" >> $S; exit 1 ;;
    esac
  done
  echo "game done $g $(date +%H:%M:%S)" >> $S
done
echo ALLDONE >> $S
