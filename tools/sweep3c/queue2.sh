#!/bin/bash
# Worker for the extra screen: takes lines "TAG VARIANT SEEDS GAMES|all" from .out/q2.txt one at a
# time (lock by mkdir), runs stage-2 invariance, logs "Q2 TAG VARIANT rc" to .out/q2_status.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
DEVG=montyhall,peg_solitaire,light_cycles_3p,race_dice,nim,corridor,breakthrough,tictactoe,kriegtictactoe,dropthree,tricks_mini,othello4,breakthrough5,connect_four,kriegmnk_5_5_4,dobutsu_shogi,drop_shogi_mini,homestead
W=${1:-x6}; until grep -q ALLDONE .out/${W}_status 2>/dev/null; do sleep 20; done
while true; do
  until mkdir .out/q2.lock 2>/dev/null; do sleep 1; done
  line=$(head -1 .out/q2.txt 2>/dev/null); [ -n "$line" ] && sed -i '' 1d .out/q2.txt
  rmdir .out/q2.lock
  if [ -z "$line" ]; then [ -f .out/q2.keep ] || break; sleep 20; continue; fi
  set -- $line; TAG=$1; V=$2; SEEDS=$3; G=$4; [ "$G" = all ] && G=$DEVG
  t=$(date +%s); echo "Q2 start $TAG $V $(date +%H:%M:%S)" >> .out/q2_status
  if [ "$TAG" = s3 ]; then
    for g in $(echo $G | tr ',' ' '); do echo "$V $g" | bash tools/sweep3c/stage3.sh; done
  elif [ "$TAG" = r1 ]; then
    PYTHONPATH=.:src python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh $PY -u tools/sweep3c/stage1r.py $V .out/r1_$V.json > .out/r1_$V.log 2>&1
  else
    PYTHONPATH=.:src python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh $PY -u tools/sweep3c/run_variant.py $V -- invariance --split dev --games $G --methods lgref_v23_c3f12k --seeds $SEEDS --rewrites $ALL --out .out/${TAG}_$V.json > .out/${TAG}_$V.log 2>&1
  fi
  echo "Q2 done $TAG $V rc=$? $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> .out/q2_status
done
