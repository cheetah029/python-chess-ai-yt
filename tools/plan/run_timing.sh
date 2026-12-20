#!/bin/bash
# Planning measurements on the 18 dev games (plan18 clone = games-batch3 + V2.3 + #551). One job at a time.
cd "$(dirname "$0")/../plan18h"
S=../plan18-out/status_timing
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 3 --min-free-gb 6 -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l ./.venv/bin/python -u"
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
GAMES="nim tictactoe corridor montyhall dropthree breakthrough5 othello4 kriegtictactoe race_dice tricks_mini peg_solitaire connect_four light_cycles_3p drop_shogi_mini dobutsu_shogi breakthrough kriegmnk_5_5_4 homestead"
echo "start $(git rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S

for g in $GAMES; do
  grep -q "^inv $g 0" $S || { t=$(date +%s); $G -m lgref.bench.experiments invariance --split dev --games $g --methods lgref_v23_c3f12i --seeds 5 --rewrites $ALL --out ../plan18-out/t_inv_$g.json > ../plan18-out/t_inv_$g.log 2>&1; echo "inv $g $? $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S; }
done
for g in $GAMES; do
  [ $g = homestead ] && continue; grep -q "^exp1 $g 0" $S || { t=$(date +%s); $G -m lgref.bench.experiments interventions --split dev --games $g --methods lgref_v23_c3f12i --dedupe --workers 2 --out ../plan18-out/t_exp1_$g.json > ../plan18-out/t_exp1_$g.log 2>&1; echo "exp1 $g $? $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S; }
done
echo ALLDONE >> $S
