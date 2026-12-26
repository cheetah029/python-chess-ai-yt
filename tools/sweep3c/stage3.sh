#!/bin/bash
# stage3.sh "VARIANT GAME" lines on stdin; one at a time through memguard.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
R=/Users/ag/Code/python-chess-ai-yt/.agents/f1p_rec; PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
while read v g; do
  o=.out/s3_${v}_${g}.json; [ -s $o ] && continue; t=$(date +%s)
  PYTHONPATH=$R:$R/src:$PWD python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l $PY -u tools/sweep3c/stage3.py $v $g $o $PWD/.out/cache > .out/s3_${v}_${g}.log 2>&1
  echo "$v $g rc=$? $(( $(date +%s) - t ))s peak=$(grep 'maximum resident' .out/s3_${v}_${g}.log | awk '{print $1}') $(date +%H:%M:%S)" >> .out/s3_status
done
