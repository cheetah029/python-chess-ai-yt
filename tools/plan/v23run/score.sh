#!/bin/bash
# After every stream reports ALLDONE: the official scorer for each split (three-part verdict, #638).
D=$(dirname "$0"); source $D/common.sh; check_start
for f in $OUT/status_*; do grep -q ALLDONE $f || { echo "not done: $f"; exit 1; }; done
cd $CODE && for split in test heldout; do
  $G -m lgref.bench.final_verdict $OUT $R/result_$split --split $split || exit 1
done
