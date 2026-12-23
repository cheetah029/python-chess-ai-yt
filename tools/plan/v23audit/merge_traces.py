"""Join trace.py's per-game parts into one trace (#648).

    python tools/plan/v23audit/merge_traces.py OUT.json PART.json ... [--at COMMIT PART.json ...]

Parts after --at were traced on COMMIT's code: their unchanged lines are moved to where they are now
(remap.py). The inputs a later edit can affect must be traced again and given before --at.
"""
import json
import subprocess  # nosec B404: git rev-parse on this repository
import sys

import remap


def main(out, parts, old=(), commit_then=None):
    lines, done, method = {}, set(), set()
    for p in parts:
        t = json.load(open(p))
        method.add(t['method'])
        done |= {tuple(x) for x in t['done']}
        for f, ls in t['lines'].items():
            lines.setdefault(f, set()).update(ls)
    moved = remap.maps(commit_then) if old else None
    for p in old:
        t = json.load(open(p))
        method.add(t['method'])
        done |= {tuple(x) for x in t['done']}
        for f, ls in t['lines'].items():
            table = moved(f)
            lines.setdefault(f, set()).update(table[x] for x in ls if x in table)
    if len(method) != 1:
        raise ValueError('parts of different methods: %s' % sorted(method))
    commit = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'lgref/identify', 'lgref/bench/methods.py'],
                            capture_output=True, text=True, check=True).stdout.strip()  # nosec B603 B607
    json.dump({'method': method.pop(), 'commit': commit, 'done': sorted(done),
               'lines': {f: sorted(v) for f, v in sorted(lines.items())}}, open(out, 'w'))
    print('%d inputs, %d lines in %d files, code %s'
          % (len(done), sum(map(len, lines.values())), len(lines), commit[:7]))


if __name__ == '__main__':
    rest = sys.argv[2:]
    if '--at' in rest:
        k = rest.index('--at')
        main(sys.argv[1], rest[:k], rest[k + 2:], rest[k + 1])
    else:
        main(sys.argv[1], rest)
