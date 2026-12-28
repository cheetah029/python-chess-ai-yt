#!/bin/bash
# After every stream reports ALLDONE: the official scorer for each split (three-part verdict, #638), then the answer-sheet check (#658).
# GAMES_TEST, GAMES_HELDOUT: the games to score (default all). A game without all its records is not scored and is reported as pending.
D=$(dirname "$0"); source $D/common.sh; check_start
for f in $OUT/status_*; do [ "$(tail -1 $f)" = ALLDONE ] || { echo "not done: $f"; exit 1; }; done
cd $CODE && for split in test heldout; do
  if [ $split = test ]; then games=$GAMES_TEST; else games=$GAMES_HELDOUT; fi
  $G -m lgref.bench.final_verdict $OUT $R/result_$split $games --split $split || exit 1
  $G tools/plan/v23run/sheet_robustness.py $OUT $R/result_$split/sheets.json --split $split ${games:+--games $games} || exit 1
done
