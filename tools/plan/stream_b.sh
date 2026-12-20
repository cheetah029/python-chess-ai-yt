#!/bin/bash
# Stream B: the other 17 games (removal check + #551 + code check), invariance (18 games x 3 methods),
# Experiment 1 (6 methods; small games, then homestead last). Gated by memguard (>= 6 GB free).
source "$(dirname "$0")/common.sh"; S=$OUT/status_B; mkdir -p $OUT; echo "start $(git -C $CODE rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
SMALL="nim montyhall corridor breakthrough tictactoe kriegtictactoe dropthree peg_solitaire tricks_mini othello4 breakthrough5 connect_four kriegmnk_5_5_4 dobutsu_shogi light_cycles_3p race_dice drop_shogi_mini"
for g in $SMALL; do
  for m in ${V7//,/ }; do
    step $S "disp $g $m" $OUT/disp_${g}_$m.log $G -m lgref.bench.v22_display run --split dev --games $g --methods $m --cache $CACHE --out $OUT/disp_${g}_$m.json || exit 1
  done
  step $S "egc $g" $OUT/egc_$g.log $G -m lgref.bench.equal_count --game $g --methods $V7 --focus lgref_v23_c3f12i --cache $CACHE --out $OUT/egc_$g.json || exit 1
  step $S "codecheck $g" $OUT/codecheck_$g.log python3 $F/cache_compare.py $CACHE $g || { echo "STOPPED: code-check difference" >> $S; exit 1; }
done
echo "large games done $(date +%H:%M:%S)" >> $S
for g in $SMALL homestead; do
  step $S "inv $g" $OUT/inv_$g.log $G -m lgref.bench.experiments invariance --split dev --games $g --methods $INV_M --seeds 5 --rewrites $ALL --out $OUT/inv_$g.json || exit 1
done
for m in $EXP1_M; do
  for g in $EXP1_GAMES; do
    step $S "exp1 $g $m" $OUT/exp1_${g}_$m.log $G -m lgref.bench.experiments interventions --split dev --games $g --methods $m --dedupe --workers 2 --out $OUT/exp1_${g}_$m.json || exit 1
  done
done
until grep -q ALLDONE $OUT/status_A; do sleep 60; done   # homestead Experiment 1 after stream A's removals
for m in $EXP1_M; do
  step $S "exp1 homestead $m" $OUT/exp1_homestead_$m.log $G -m lgref.bench.experiments interventions --split dev --games homestead --methods $m --dedupe --workers 2 --out $OUT/exp1_homestead_$m.json || exit 1
done
echo ALLDONE >> $S
