#!/bin/bash
# Start V2.3's test and held-out runs: five streams, each detached (nohup). Requires FROZEN.
# The three large held-out games run side by side, one stream each, longest first; memguard holds any job
# that would leave less than 6 GB free, so the streams never exceed the memory limit.
D=$(dirname "$0"); source $D/common.sh; check_start; mkdir -p $OUT
H=$(cd $CODE && ./.venv/bin/python -c "from lgref.bench import catalog; print(' '.join(catalog.in_split('heldout')))")
T=$(cd $CODE && ./.venv/bin/python -c "from lgref.bench import catalog; print(' '.join(catalog.in_split('test')))")
BIG="property_mini gardner_minichess yahtzee"
REST=""; for g in $H; do case " $BIG " in (*" $g "*) ;; (*) REST="$REST $g";; esac; done
for g in $BIG; do nohup bash $D/stream.sh $g heldout $g > $OUT/stream_$g.log 2>&1 & done
nohup bash $D/stream.sh heldout heldout $REST > $OUT/stream_heldout.log 2>&1 &
nohup bash $D/stream.sh test test $T > $OUT/stream_test.log 2>&1 &
echo "started: $BIG | heldout: $REST | test: $T"
