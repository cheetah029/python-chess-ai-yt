"""Lines of V2.3's consensus code that no traced run reached (#648).

    python tools/plan/v23audit/consensus_gaps.py TRACE.json

The retrace runs the consensus in full on each game's original only (trace.py --cache). A line a rewrite
alone would reach shows here: every line listed must be explained, by an option V2.3 leaves off, by the
older methods' branch, or by a case that cannot arise.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CODE = {'lgref/identify/v2.py': ('co_assignment', 'run_seeds'),
        'lgref/identify/cluster.py': ('calibrate_resolution', 'cluster', 'coverage', '_base_communities',
                                      '_generic_service', 'weighted_graph', 'position_order', 'assign_ownership',
                                      '_test_sites', '_overlaps'),
        'lgref/identify/v23_order.py': ('start_order', 'symmetrize', 'slot_labels', '_content_graph', '_refine',
                                        '_stable')}


def code_lines(path, names):
    """{function: its executable lines}, nested functions included."""
    top = compile(open(path, encoding='utf-8').read(), path, 'exec')
    import dis
    out, stack = {}, [(top, None)]
    while stack:
        code, owner = stack.pop()
        for c in code.co_consts:
            if hasattr(c, 'co_code'):
                own = owner or (c.co_name if c.co_name in names else None)
                if own:
                    out.setdefault(own, set()).update(ln for _, ln in dis.findlinestarts(c) if ln > c.co_firstlineno)
                stack.append((c, own))
    return out


def main(trace):
    lines = json.load(open(trace))['lines']
    for rel, names in CODE.items():
        text = open(os.path.join(REPO, rel), encoding='utf-8').read().split('\n')
        got = set(lines.get(rel, ()))
        found = code_lines(os.path.join(REPO, rel), names)
        for name in sorted(found):
            for ln in sorted(found[name] - got):
                print('%s:%d %s | %s' % (rel, ln, name, text[ln - 1].strip()[:110]))


if __name__ == '__main__':
    main(sys.argv[1])
