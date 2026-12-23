"""Join trace.py's per-game parts into one trace (#648).   merge_traces.py OUT.json PART.json ..."""
import json
import subprocess  # nosec B404: git rev-parse on this repository
import sys


def main(out, parts):
    lines, done, method = {}, set(), set()
    for p in parts:
        t = json.load(open(p))
        method.add(t['method'])
        done |= {tuple(x) for x in t['done']}
        for f, ls in t['lines'].items():
            lines.setdefault(f, set()).update(ls)
    if len(method) != 1:
        raise ValueError('parts of different methods: %s' % sorted(method))
    commit = subprocess.run(['git', 'log', '-1', '--format=%H', '--', 'lgref/identify', 'lgref/bench/methods.py'],
                            capture_output=True, text=True, check=True).stdout.strip()  # nosec B603 B607
    json.dump({'method': method.pop(), 'commit': commit, 'done': sorted(done),
               'lines': {f: sorted(v) for f, v in sorted(lines.items())}}, open(out, 'w'))
    print('%d inputs, %d lines in %d files, code %s'
          % (len(done), sum(map(len, lines.values())), len(lines), commit[:7]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
