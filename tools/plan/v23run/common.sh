# Shared settings for V2.3's test and held-out runs (sourced). v23-heldout-and-test-run-plan.md, sections 6-7.
# Set before starting: FROZEN=<40-char frozen commit SHA>. CODE is a clone checked out at FROZEN.
# R is a new, empty folder for each frozen commit: `lgref_v23` names whatever is frozen, and records of an earlier freeze must not be found here.
R=${R:-/Users/ag/Code/python-chess-ai-yt/.agents/final_run}
CODE=$R/code; CACHE=$R/cache; OUT=$R/out
: "${FROZEN:?set FROZEN to the frozen commit SHA}"
export LGREF_HELDOUT_FINAL_RUN=$FROZEN
# memguard: up to 5 heavy jobs, each waits for 6 GB free (the 6 GB gate stays; the watchdog stops the newest on pressure)
G="python3 $HOME/.local/memguard/memguard.py run --max-jobs 5 --min-free-gb 6 -- $HOME/.local/memguard/isolated.sh ./.venv/bin/python -u"
V8=random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f,lgref_v23_c3f12k,lgref_v23      # 12k, the first freeze, beside V2.3 (#653)
EXP1_M="lgref_v23 lgref_v22 lgref_v23_c3f lgref_v23_c3f12k random_matched lgref lgref_v21_ra"
EXP2_M=lgref_v23,random_matched_v23,random_matched,lgref,lgref_v2,lgref_v21_ra,lgref_v22,lgref_v23_c3f,lgref_v23_c3f12k
ALL=scramble,reorder,extract,inline,duplicate,permute,successor_relation,successor_block,next_helper,legal_helper,permute_does,case_split,unfold_cases,implied_legal,keyword_reads,share_condition,guarded_successor
IN_PARTS=${IN_PARTS-monopoly}               # V2.3's rewordings of this game in four parts, three at a time: one grouping takes minutes (review 39)
PARTS="$(echo $ALL | tr , '\n' | awk '{a[NR%4]=a[NR%4] (a[NR%4]?",":"") $0} END {for(i=0;i<4;i++) print a[i]}')"
V1_STUCK=${V1_STUCK-yahtzee checkers_8x8}  # V1's removals never ended there (2026-12-23): neither they nor the equal-count step, which reads them, is started (review 39)
step() {  # step STATUSFILE LABEL LOG command...: skipped if already done (resumable)
  local S=$1 L=$2 LOG=$3; shift 3
  grep -q "^$L 0 " $S 2>/dev/null && return 0
  local t=$(date +%s); (cd $CODE && "$@") > $LOG 2>&1; local r=$?
  echo "$L $r $(( $(date +%s) - t ))s $(date +%H:%M:%S)" >> $S
  return $r
}
one_only() {  # one_only NAME: refuses if a stream of this name still runs; two would write the same files (review 39)
  local L=$OUT/lock_$1 other
  if ! ( set -o noclobber; echo $$ > $L ) 2>/dev/null; then other=$(cat $L); kill -0 "$other" 2>/dev/null && { echo "stream $1 is running already ($other)"; exit 1; }; echo $$ > $L; fi
  trap "rm -f $L" EXIT
  trap 'exit 143' TERM INT HUP               # bash takes a signal once its job has ended: the lock stays as long as the job runs (review 41)
}
check_start() {  # the run starts only at the frozen commit, with the declaration naming it. No commit can name itself: CODE is FROZEN plus later
                 # commits that touch nothing but the declaration (2026-12-28; before, this check could never pass).
  local D=docs/paper-a/heldout-final-run.md
  [ "$(cd "$(dirname "${BASH_SOURCE[0]}")" && git rev-parse HEAD 2>/dev/null)" = "$(git -C $CODE rev-parse HEAD)" ] || { echo "these scripts are not those of CODE"; exit 1; }
  [ -z "$(git -C $CODE status --porcelain --untracked-files=no)" ] || { echo "CODE has local edits"; exit 1; }
  git -C $CODE merge-base --is-ancestor $FROZEN HEAD || { echo "CODE does not come from FROZEN"; exit 1; }
  [ -z "$(git -C $CODE diff --name-only $FROZEN HEAD -- . ":!$D")" ] || { echo "CODE differs from FROZEN in more than the declaration"; exit 1; }
  grep -q "^Frozen commit: $FROZEN" $CODE/$D || { echo "$D does not name FROZEN"; exit 1; }
  mkdir -p $OUT; [ -e $OUT/FROZEN ] || { [ -z "$(ls $OUT)" ] || { echo "$OUT holds records of nobody knows which commit"; exit 1; }; echo $FROZEN > $OUT/FROZEN; }
  [ "$(cat $OUT/FROZEN)" = "$FROZEN" ] || { echo "$OUT belongs to another frozen commit"; exit 1; }
}
