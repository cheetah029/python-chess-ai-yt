#!/bin/bash
# Large games re-measured on the measurement tree + #589 (successor digests), plan18h. One job at a time.
cd "$(dirname "$0")/../plan18h"
S=../plan18-out/status_h589
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 3 --min-free-gb 6 -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l ./.venv/bin/python -u"
echo "start $(git rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
for g in race_dice connect_four kriegmnk_5_5_4 dobutsu_shogi light_cycles_3p drop_shogi_mini homestead; do
  grep -q "^measure $g 0" $S || { t=$(date +%s); $G ../plan18-out/measure_game.py $g ../plan18-out/h589_$g.json > ../plan18-out/h589_$g.log 2>&1; echo "measure $g $? $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S; }
done
echo ALLDONE >> $S
