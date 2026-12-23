#!/bin/bash
# Stage 2 (#645): invariance at SEEDS seeds (17 rewrites) for each variant in .out/s2_order.txt,
# all 18 dev games per job, at most $(cat .out/slots) jobs at once, each through memguard. Resumable.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
SEEDS=${SEEDS:-1}; ORDER=${ORDER:-.out/s2_order.txt}; TAG=${TAG:-s2}
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
GAMES=${GAMES:-montyhall,peg_solitaire,light_cycles_3p,race_dice,nim,corridor,breakthrough,tictactoe,kriegtictactoe,dropthree,tricks_mini,othello4,breakthrough5,connect_four,kriegmnk_5_5_4,dobutsu_shogi,drop_shogi_mini,homestead}
S=.out/${TAG}_status
run() { v=$1; t=$(date +%s)
  PYTHONPATH=.:src python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l $PY -u tools/sweep3c/run_variant.py $v -- invariance --split dev --games $GAMES --methods lgref_v23_c3f12k --seeds $SEEDS --rewrites $ALL --out .out/${TAG}_$v.json > .out/${TAG}_$v.log 2>&1
  echo "$v rc=$? $(( $(date +%s) - t ))s peak=$(grep 'maximum resident' .out/${TAG}_$v.log | awk '{print $1}') $(date +%H:%M:%S)" >> $S; }
echo "start $(date +%H:%M:%S) seeds=$SEEDS" >> $S
while read v; do
  [ -s .out/${TAG}_$v.json ] && continue
  while [ "$(jobs -rp | wc -l)" -ge "$(cat .out/slots)" ]; do sleep 5; done
  run $v &
  sleep 2
done < $ORDER
wait; echo "ALLDONE $(date +%H:%M:%S)" >> $S
