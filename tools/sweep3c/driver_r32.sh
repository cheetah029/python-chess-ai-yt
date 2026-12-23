#!/bin/bash
# One heavy job at a time (coordinator, 2026-12-23): r32 follow-ups, then the slot candidates on r32.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
DEVG=montyhall,peg_solitaire,light_cycles_3p,race_dice,nim,corridor,breakthrough,tictactoe,kriegtictactoe,dropthree,tricks_mini,othello4,breakthrough5,connect_four,kriegmnk_5_5_4,dobutsu_shogi,drop_shogi_mini,homestead
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh"
log() { echo "D $* $(date +%H:%M:%S)" >> .out/driver_status; }
while pgrep -f "run_variant.py" >/dev/null; do sleep 30; done
log done x10 i25_stub_guards
PYTHONPATH=.:src $G $PY -u tools/sweep3c/run_variant.py cg_r32_t0.95 -- invariance --split dev --games $DEVG --methods lgref_v23_c3f12k --seeds 5 --rewrites $ALL --out .out/x21_cg_r32_t0.95.json > .out/x21_cg_r32_t0.95.log 2>&1
log done x21 cg_r32_t0.95 rc=$?
for g in nim corridor homestead breakthrough drop_shogi_mini; do echo "cg_r32_t0.95 $g"; done | bash tools/sweep3c/stage3.sh
log done s3 cg_r32_t0.95
changed() {   # games where variant $1's stage-1 groups differ from r32's
  $PY -c "
import json
a=json.load(open('.out/s1_$1.json'))['games']; b=json.load(open('.out/s1_cg_r32_t0.95.json'))['games']
print(' '.join(g for g in b if a[g]['hash']!=b[g]['hash']))"
}
for v in r32+i6 r32+hub5 r32+i6+slot3 r32+i6+hub5; do
  if [ -f .out/driver_skip_$v ]; then log skip $v; continue; fi
  echo $v > .out/variant_names.txt; P=1 bash tools/sweep3c/stage1_all.sh > /dev/null 2>&1
  CH=$(changed $v); log s1 $v changed: $CH
  PYTHONPATH=.:src $G $PY -u tools/sweep3c/run_variant.py $v -- invariance --split dev --games $DEVG --methods lgref_v23_c3f12k --seeds 1 --rewrites $ALL --out .out/x22_$v.json > .out/x22_$v.log 2>&1
  log done x22 $v rc=$?
  PYTHONPATH=.:src $G $PY -u tools/sweep3c/property_variant.py $v .out/prop_$v.json > .out/prop_$v.log 2>&1
  log done prop $v $(grep '^PROPERTY' .out/prop_$v.log)
  for g in $CH; do echo "$v $g"; done | bash tools/sweep3c/stage3.sh
  log done s3 $v
done
log ALL_DONE
bash tools/sweep3c/queue2.sh x6
