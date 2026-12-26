#!/bin/bash
# Stage 1 for every variant in variants.build(), 4 at a time, resumable.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
PY=/Users/ag/Code/python-chess-ai-yt/.venv/bin/python
one() { v=$1; [ -s .out/s1_$v.json ] && exit 0; PYTHONPATH=.:src $HOME/.local/memguard/isolated.sh /usr/bin/time -l $PY -u tools/sweep3c/stage1.py $v .out/s1_$v.json > .out/s1_$v.log 2>&1; echo "$v rc=$? peak=$(grep 'maximum resident' .out/s1_$v.log | awk '{print $1}') $(date +%H:%M:%S)" >> .out/s1_status; }
export -f one; export PY
xargs -P ${P:-1} -I{} bash -c 'one {}' < .out/variant_names.txt
echo S1DONE >> .out/s1_status
