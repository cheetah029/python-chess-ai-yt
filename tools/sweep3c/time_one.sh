#!/bin/bash
# Time one sweep variant's cheap scoring (invariance, 17 rewrites x 5 seeds) on the 18 dev games, one game per process.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
O=$PWD/.out; S=$O/status
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
GAMES="montyhall peg_solitaire light_cycles_3p race_dice nim corridor breakthrough tictactoe kriegtictactoe dropthree tricks_mini othello4 breakthrough5 connect_four kriegmnk_5_5_4 dobutsu_shogi drop_shogi_mini homestead"
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
echo "start $(git rev-parse --short HEAD) $(date +%H:%M:%S)" >> $S
for g in $GAMES; do
  grep -q "^inv $g 0" $S && continue
  t=$(date +%s)
  PYTHONPATH=.:src python3 $HOME/.local/memguard/memguard.py run -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l $PY -u tools/sweep3c/run_variant.py weight shared_state 5.0 -- invariance --split dev --games $g --methods lgref_v23_c3f12k --seeds 5 --rewrites $ALL --out $O/inv_$g.json > $O/inv_$g.log 2>&1
  rc=$?; mem=$(grep "maximum resident" $O/inv_$g.log | awk '{print $1}')
  echo "inv $g $rc $(( $(date +%s) - t ))s peak=$mem $(date +%H:%M:%S)" >> $S
done
echo ALLDONE >> $S
