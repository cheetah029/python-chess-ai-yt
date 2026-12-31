#!/bin/bash
# One stream: stream.sh NAME SPLIT GAME... Each game's stages come from lgref.bench.run_stages (#644):
# removal (8 versions, validity inside) and #551, Experiment 1 where targeted variants exist, invariance with the
# game's own methods (all versions on Monopoly), Experiment 2 (30 seeds) and the snapshot.
# A step that fails is noted and the others go on. Set DISP_M, E1_M, INV_M + INV_NAME=inv23, E2_M + E2_NAME=exp2n to group
# only V2.3 afresh, when the older versions' records are kept (merge_rewordings.py joins the rewording records; the scorer checks them all).
source "$(dirname "$0")/common.sh"; NAME=$1 SPLIT=$2; shift 2
S=$OUT/status_$NAME; FAILED=0; check_start
echo "start $NAME $(git -C $CODE rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
STAGES=$(cd $CODE && ./.venv/bin/python -m lgref.bench.run_stages --split $SPLIT) || exit 1
for g in "$@"; do
  line=$(echo "$STAGES" | grep "^$g ") || { echo "$g is not in the $SPLIT split" >> $S; exit 1; }
  for st in ${line#$g }; do
    case $st in
      removal) for m in ${DISP_M:-${V8//,/ }}; do
          case "$m $V1_STUCK " in ("lgref "*" $g "*|"lgref $g "*) echo "disp $g lgref left out: V1's removals of this game never ended" >> $S; continue ;; esac
          step $S "disp $g $m" $OUT/disp_${g}_$m.log $G -m lgref.bench.v22_display run --split $SPLIT --games $g --methods $m --cache $CACHE --out $OUT/disp_${g}_$m.json || FAILED=1
        done ;;
      equal_count) case " $V1_STUCK " in (*" $g "*) echo "egc $g left out: V1's removals of this game never ended, so there is nothing to compare with; the game is pending" >> $S; continue ;; esac
          step $S "egc $g" $OUT/egc_$g.log $G -m lgref.bench.equal_count --game $g --methods $V8 --focus lgref_v23 --cache $CACHE --out $OUT/egc_$g.json || FAILED=1 ;;
      experiment1) for m in ${E1_M:-$EXP1_M}; do
          step $S "exp1 $g $m" $OUT/exp1_${g}_$m.log $G -m lgref.bench.experiments interventions --split $SPLIT --games $g --methods $m --dedupe --workers 2 --out $OUT/exp1_${g}_$m.json || FAILED=1
        done ;;
      invariance:*) step $S "inv $g" $OUT/inv_$g.log $G -m lgref.bench.experiments invariance --split $SPLIT --games $g --methods ${INV_M:-${st#invariance:}} --seeds 5 --rewrites $ALL --out $OUT/${INV_NAME:-inv}_$g.json || FAILED=1 ;;
      experiment2) step $S "exp2 $g" $OUT/exp2_$g.log $G -m lgref.bench.experiments groupings --split $SPLIT --games $g --methods ${E2_M:-$EXP2_M} --seeds 30 --out $OUT/${E2_NAME:-exp2}_$g.json || FAILED=1 ;;
      snapshot) step $S "snap $g" $OUT/snap_$g.log $G -m lgref.bench.v23_snapshot --split $SPLIT --games $g --out $OUT/snap_$g.json || FAILED=1 ;;
      *) echo "unknown stage $st" >> $S; exit 1 ;;
    esac
  done
  echo "game done $g $(date +%H:%M:%S)" >> $S
done
# last in its stream, as no other step reads it (score.sh does wait for it): the rewordings by meaning, seed 0, V2.3 and the three released
# versions (declared 2026-12-30)
for g in "$@"; do
  step $S "mean $g" $OUT/mean_$g.log $G -m lgref.bench.meaning_rewrites --split $SPLIT --games $g --out $OUT/mean_$g.json || FAILED=1
done
[ $FAILED = 0 ] && echo ALLDONE >> $S || echo "ENDED WITH FAILED STEPS" >> $S
