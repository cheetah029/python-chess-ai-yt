"""Where can v2.subject_parts' floor matter? (#645, #648)

    python tools/plan/v23audit/parts_census.py OUT.json CACHE_DIR [SLOT]

A helper relation whose every rule names exactly one subject is split by subject when it names at least
2 different ones. This lists, over the 18 development games and their 17 rewrites, with the subject slot's
floor at SLOT (default 4), each input where some such helper names 2 or 3: only there can a floor of 3 or 4
change anything. The counts do not depend on the seed (subject_parts reads no consensus).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import invariance_property as ip  # noqa: E402
import new_choices  # noqa: E402
import older_methods  # noqa: E402
import slot_floor  # noqa: E402

LINE = 'if len(set(found)) >= floor:'


def main(out, folder, slot='4'):
    from lgref.bench.experiments import grouping_for
    from lgref.identify import clauses, v2
    new_choices.patch('slot' + slot)
    log = []
    v2.__dict__['_parts'] = log
    new_choices.source_edit('subject_parts', LINE, '_parts.append((pred, len(set(found))))\n            ' + LINE)
    v2.co_assignment = older_methods.cached(v2.co_assignment, folder, {'hit': 0, 'miss': 0})
    rec = {}
    for game in ip.DEV:
        for rw in slot_floor.rewrite_names():
            del log[:]
            grouping_for(slot_floor.METHOD, clauses.normalize(slot_floor.forms_of(game, rw)), 0)
            small = sorted({n for _p, n in log if n in (2, 3)})
            if small:
                rec['%s|%s' % (game, rw)] = small
        print(game, {k.split('|')[1]: v for k, v in rec.items() if k.startswith(game + '|')} or 'none', flush=True)
    json.dump(rec, open(out, 'w'))


if __name__ == '__main__':
    main(*sys.argv[1:])
