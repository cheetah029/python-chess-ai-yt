"""Move the registry's line-keyed tables from one commit's code to the working tree (#648).

    python tools/plan/v23audit/remap.py OLD_COMMIT [--write]

decisions.py, independent.py and evidence.py name code as `path.py:LINE` or `path.py:LINE-LINE` (and v23.py's rule
chain by line number). Every unchanged line is moved to where it now is (difflib over whole files). A
line that was edited or deleted has no new place: it is listed, and left as it was with --write, so
the registry build then fails on it until it is judged again. Nothing is moved by guess.
"""
import difflib
import os
import re
import subprocess  # nosec B404: git show on this repository
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
REF = re.compile(r'(lgref/[\w/]+\.py):(\d+)(?:-(\d+))?')


def line_map(old, new):
    """{old line number: new line number} for the unchanged lines (1-based)."""
    out = {}
    for tag, a, b, c, _d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == 'equal':
            out.update({a + k + 1: c + k + 1 for k in range(b - a)})
    return out


def maps(commit, root=REPO):
    cache = {}

    def of(path):
        if path not in cache:
            got = subprocess.run(['git', 'show', '%s:%s' % (commit, path)], cwd=root,  # nosec B603 B607
                                 capture_output=True, text=True)
            now = os.path.join(root, path)
            cache[path] = (line_map(got.stdout.split('\n'), open(now, encoding='utf-8').read().split('\n'))
                           if got.returncode == 0 and os.path.exists(now) else None)
        return cache[path]
    return of


def remap_text(text, of):
    """(text with every reference moved, the references that have no new place)."""
    lost = []

    def sub(m):
        table = of(m.group(1))
        if table is None:
            return m.group(0)
        a, b = int(m.group(2)), int(m.group(3) or m.group(2))
        inside = [table[k] for k in range(a, b + 1) if k in table]
        if not inside or (a == b and a not in table):
            lost.append(m.group(0))
            return m.group(0)
        if b > a:                              # a range keeps its first and last surviving lines
            return '%s:%d-%d' % (m.group(1), min(inside), max(inside))
        return '%s:%d' % (m.group(1), inside[0])
    return REF.sub(sub, text), lost


def main(argv):
    of = maps(argv[0])
    for name in ('decisions.py', 'independent.py', 'evidence.py'):
        path = os.path.join(HERE, name)
        text = open(path, encoding='utf-8').read()
        new, lost = remap_text(text, of)
        if name == 'decisions.py':
            table = of('lgref/identify/v23.py')

            def chain(m):
                return re.sub(r'(\d+)(?=: \'Amendment)', lambda k: str(table.get(int(k.group(1)), k.group(1))),
                              m.group(0))
            new = re.sub(r'^CHAIN = \{.*?\}', chain, new, flags=re.S | re.M)
        print('%s: %d references without a new place: %s' % (name, len(lost), ', '.join(sorted(set(lost)))))
        if '--write' in argv:
            open(path, 'w', encoding='utf-8').write(new)


if __name__ == '__main__':
    main(sys.argv[1:])
