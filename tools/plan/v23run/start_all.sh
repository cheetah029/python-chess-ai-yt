#!/bin/bash
# Start V2.3's test and held-out runs: seven streams, each detached (nohup). Requires FROZEN.
# The four large held-out games and checkers_8x8 run side by side, one stream each, so that no other game waits for them; memguard holds any job
# that would leave less than 6 GB free, so the streams never exceed the memory limit.
D=$(dirname "$0"); source $D/common.sh; check_start; mkdir -p $OUT
H=$(cd $CODE && ./.venv/bin/python -c "from lgref.bench import catalog; print(' '.join(catalog.in_split('heldout')))")
T=$(cd $CODE && ./.venv/bin/python -c "from lgref.bench import catalog; print(' '.join(catalog.in_split('test')))")
BIG="monopoly property_mini gardner_minichess yahtzee"      # held-out; checkers_8x8 is a test game
REST=""; for g in $H; do case " $BIG " in (*" $g "*) ;; (*) REST="$REST $g";; esac; done
for g in $BIG; do nohup bash $D/stream.sh $g heldout $g > $OUT/stream_$g.log 2>&1 & done
nohup bash $D/stream.sh heldout heldout $REST > $OUT/stream_heldout.log 2>&1 &
TREST=""; for g in $T; do [ $g = checkers_8x8 ] || TREST="$TREST $g"; done
nohup bash $D/stream.sh checkers_8x8 test checkers_8x8 > $OUT/stream_checkers_8x8.log 2>&1 &
nohup bash $D/stream.sh test test $TREST > $OUT/stream_test.log 2>&1 &
echo "started: $BIG | heldout: $REST | test: $TREST | checkers_8x8"
