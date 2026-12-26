"""Which functions does V2.3 call with the order-free scope closed? (#648, #653)

    python tools/plan/v23audit/scope_check.py [GAME ...]

Every order-free rule is switched by v23_order.active(), so a step that runs outside scope() silently uses
12k's rule. Profiles `methods.lgref_v23` on each game, as written and under the 17 rewrites, and lists every
function of lgref/ and ggp/ entered while the scope is closed. The consensus is replaced by one run: which
functions are entered does not depend on how many runs there are.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
#: outside by design: the entry point, opening the scope, handing the groups back with the caller's ids, putting copies
#: beside their originals, and the display notes, which are made from the final groups and have no order-free variant
EXPECTED = {('lgref/bench/methods.py', 'lgref_v23'), ('lgref/bench/methods.py', 'lgref_v23_c3f12l'),
            ('lgref/identify/v23_order.py', 'scope'), ('lgref/identify/v23_order.py', 'map_back'),
            ('lgref/identify/v23_order.py', '_remap'), ('lgref/identify/v23_order.py', 'node_id'),
            ('lgref/identify/v23_order.py', 'with_twins'), ('lgref/identify/v2.py', 'also_used_by'),
            ('lgref/identify/v2.py', 'fact_headings'), ('lgref/identify/clauses.py', 'node_id'),
            ('lgref/identify/v2.py', '__init__')}          # Candidate, rebuilt by _remap


def outside(forms, rel=REPO):
    """{(file, function)} entered while the scope is closed, grouping `forms` with V2.3."""
    from lgref.bench import methods
    from lgref.identify import clauses, v23, v23_lone, v23_order  # noqa: F401  (imported before profiling)
    nodes, seen, state = clauses.normalize(forms), set(), v23_order._STATE

    def profile(frame, event, _arg):
        if event == 'call' and not state['on']:
            path = frame.f_code.co_filename
            if path.startswith((os.path.join(rel, 'lgref'), os.path.join(rel, 'ggp'))):
                seen.add((os.path.relpath(path, rel), frame.f_code.co_name))
    runs, v23_order.RUNS = v23_order.RUNS, 1
    sys.setprofile(profile)
    try:
        methods.V2_METHODS['lgref_v23'](nodes)
    finally:
        sys.setprofile(None)
        v23_order.RUNS = runs
    return {s for s in seen if not s[1].startswith('<')}


def main(games):
    import invariance_property as ip
    import slot_floor
    seen = set()
    for game in games or ip.DEV:
        for rw in slot_floor.rewrite_names():
            seen |= outside(slot_floor.forms_of(game, rw))
        print(game, len(seen), flush=True)
    for s in sorted(seen):
        print('  %s %s%s' % (s[0], s[1], '' if s in EXPECTED else '   <-- NOT EXPECTED'))


if __name__ == '__main__':
    main(sys.argv[1:])
