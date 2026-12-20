# shared settings for the final run (sourced)
F=/Users/ag/Code/python-chess-ai-yt/.agents/final
CODE=$F/code
CACHE=$F/cache
OUT=$F/out
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 3 --min-free-gb 6 -- $HOME/.local/memguard/isolated.sh ./.venv/bin/python -u"
V7=random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f,lgref_v23_c3f12i
EXP1_M="lgref_v23_c3f12i lgref_v22 lgref_v23_c3f random_matched lgref lgref_v21_ra"
INV_M=lgref_v23_c3f12i,lgref_v22,lgref_v23_c3f
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
EXP1_GAMES="tictactoe nim corridor breakthrough5 othello4 breakthrough"
step() {  # step STATUSFILE LABEL LOG command...
  local S=$1 L=$2 LOG=$3; shift 3
  grep -q "^$L 0 " $S && return 0
  local t=$(date +%s); (cd $CODE && "$@") > $LOG 2>&1; local r=$?
  echo "$L $r $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S
  return $r
}
