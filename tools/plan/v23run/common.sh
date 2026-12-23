# Shared settings for V2.3's test and held-out runs (sourced). v23-heldout-and-test-run-plan.md, sections 6-7.
# Set before starting: FROZEN=<40-char frozen commit SHA>. CODE is a clone checked out at FROZEN.
R=${R:-/Users/ag/Code/python-chess-ai-yt/.agents/v23run}
CODE=$R/code; CACHE=$R/cache; OUT=$R/out
: "${FROZEN:?set FROZEN to the frozen commit SHA}"
export LGREF_HELDOUT_FINAL_RUN=$FROZEN
export LGREF_SAMPLER_CACHE=$CACHE   # #654: Experiment 1 reads the removal cache's sampler orders
# memguard: up to 5 heavy jobs, each waits for 6 GB free (the 6 GB gate stays; the watchdog stops the newest on pressure)
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 5 --min-free-gb 6 -- $HOME/.local/memguard/isolated.sh ./.venv/bin/python -u"
V7=random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f,lgref_v23
EXP1_M="lgref_v23 lgref_v22 lgref_v23_c3f random_matched lgref lgref_v21_ra"
EXP2_M=lgref_v23,random_matched_v23,random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
step() {  # step STATUSFILE LABEL LOG command...: skipped if already done (resumable)
  local S=$1 L=$2 LOG=$3; shift 3
  grep -q "^$L 0 " $S 2>/dev/null && return 0
  local t=$(date +%s); (cd $CODE && "$@") > $LOG 2>&1; local r=$?
  echo "$L $r $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S
  return $r
}
check_start() {  # the run starts only at the frozen commit, with the declaration naming it
  [ "$(git -C $CODE rev-parse HEAD)" = "$FROZEN" ] || { echo "CODE is not at FROZEN"; exit 1; }
  [ -z "$(git -C $CODE status --porcelain --untracked-files=no)" ] || { echo "CODE has local edits"; exit 1; }
  grep -q "^Frozen commit: $FROZEN" $CODE/docs/paper-a/heldout-final-run.md || { echo "heldout-final-run.md does not name FROZEN"; exit 1; }
}
