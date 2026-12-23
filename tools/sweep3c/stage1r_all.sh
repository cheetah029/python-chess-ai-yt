#!/bin/bash
# Stage 1R for every variant in .out/r1_names.txt (base first), 2 at a time, resumable.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
one() { v=$1; [ -s .out/r1_$v.json ] && exit 0; PYTHONPATH=.:src python3 $HOME/.local/memguard/memguard.py run --max-jobs 7 -- $HOME/.local/memguard/isolated.sh /usr/bin/time -l $PY -u tools/sweep3c/stage1r.py $v .out/r1_$v.json > .out/r1_$v.log 2>&1; echo "$v rc=$? $(date +%H:%M:%S)" >> .out/r1_status; }
export -f one; export PY
xargs -P ${P:-2} -I{} bash -c 'one {}' < .out/r1_names.txt
echo R1DONE >> .out/r1_status
