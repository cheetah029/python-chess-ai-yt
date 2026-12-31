#!/bin/bash
# After every stream reports ALLDONE: the official scorer for each split (three-part verdict, #638), then the answer-sheet check (#658).
# GAMES_TEST, GAMES_HELDOUT: the games to score (default all). A game that lacks records is not scored and is named as pending; any other fault stops.
D=$(dirname "$0"); source $D/common.sh; check_start
for f in $OUT/status_*; do case "$(tail -1 $f)" in
  ALLDONE) ;; "ENDED WITH FAILED STEPS") echo "failed steps in $f: games without their records are named as pending, in the verdict or beside it" ;; *) echo "not done: $f"; exit 1 ;; esac; done
cd $CODE && for split in test heldout; do
  if [ $split = test ]; then games=$GAMES_TEST; else games=$GAMES_HELDOUT; fi
  $G -m lgref.bench.final_verdict $OUT $R/result_$split $games --split $split --pending || exit 1
  games=$(./.venv/bin/python -c "import json; print(','.join(json.load(open('$R/result_$split/final_scores.json'))))")
  [ -n "$games" ] || { echo "$split: every game is pending"; continue; }
  $G tools/plan/v23run/sheet_robustness.py $OUT $R/result_$split/sheets.json --split $split --games $games || exit 1
done
$G tools/plan/v23run/records.py beside $OUT $R || exit 1            # Experiment 2, and every record that is missing beside the verdict
$G tools/plan/v23run/meaning_table.py $OUT > $R/meaning.md      # the rewordings by meaning, described and not part of the verdict
