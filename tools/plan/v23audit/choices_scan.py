"""Candidate sites of non-numeric decisions on V2.3's executed lines (#648): sorts, min/max, next()
over ordered things, sums/means, early-exit loops. Printed for item-by-item judgement."""
import ast
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CALLS = ('sorted', 'sort', 'min', 'max', 'next', 'sum', 'mean', 'index', 'most_common')


def scan(reg):
    out = []
    for rel, lines in sorted(reg['lines'].items()):
        ran = set(lines)
        src = open(os.path.join(REPO, rel)).read()
        tree = ast.parse(src)
        text = src.split('\n')
        for node in ast.walk(tree):
            ln = getattr(node, 'lineno', None)
            if ln not in ran:
                continue
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', '')
                if name in CALLS:
                    out.append((rel, ln, name, text[ln - 1].strip()[:150]))
            if isinstance(node, (ast.For,)) and any(isinstance(n, (ast.Break, ast.Return)) for n in ast.walk(node)):
                out.append((rel, ln, 'first-found loop', text[ln - 1].strip()[:150]))
    return sorted(set(out))


if __name__ == '__main__':
    for row in scan(json.load(open(sys.argv[1]))):
        print('%s:%d [%s] %s' % row)
