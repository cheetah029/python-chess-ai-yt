"""How many random games does the working-game check need? (E46; user question, 2026-12-25)

    python tools/plan/v23audit/validity_games.py RECORDS_DIR OUT_DIR GAME [METHOD ...]

A removal counts as a working game only if 40 random games of the edited game (seed 7) show no defect. Each random
game has its own generator, so the first n of 160 games are the n games the check would play: one set of games gives
the verdict at 5, 10, 20, 40, 80 and 160. Only removals that reach this step can change (working ones, and those that
fail in their own play). Their texts are rebuilt from the same groups, and the verdict at 40 must be the recorded one
unless the record's 200-move stop explains it. Development games only; writes one JSON per game.
"""
import json
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
from lgref.bench import behaviour, catalog, experiments as ex, v22_display as vd, wellformed  # noqa: E402

COUNTS = (5, 10, 20, 40, 80, 160)


def first_bad_game(text, plies):
    """The 1-based number of the first random game that shows a defect; None if 160 games show none."""
    events = []
    try:
        wellformed.walk(text, games=max(COUNTS), seed=7, max_plies=plies, keep=False,
                        on_state=lambda i, p, s: events.append((i, s)))
    except Exception:                              # noqa: BLE001  (the check counts it as a failure)
        return events[-1][0] + 1 if events else 1
    first = {}
    for i, state in events:
        first.setdefault(state, i)
    by_game = {}
    for state, i in first.items():
        by_game.setdefault(i, []).append(state)
    for i in sorted(by_game):
        try:
            if wellformed.check(text, by_game[i]):
                return i + 1
        except Exception:                          # noqa: BLE001
            return i + 1
    return None


def main(records, out, game, *methods):
    if catalog.game(game).split != 'dev':
        raise SystemExit(game + ' is not a development game')
    base = open(catalog.game_path(game)).read()
    plies, nodes, start = behaviour.own_play_stop(base) + 1, ex._nodes(game), time.time()
    res, seen = {'game': game, 'plies': plies, 'rows': [], 'not_reproduced': []}, {}
    for m in methods or ('random_matched', 'lgref', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f12k'):
        rows = json.load(open(os.path.join(records, 'disp_%s_%s.json' % (game, m))))['rows']
        items = {k: item for k, item, _e in vd.display_interventions(nodes, ex.grouping_for(m, nodes, 0), 'ownership')}
        for r in rows:
            if r['procedure'] != 'ownership' or r['method'] != m or r.get('draw') is not None or r.get('empty'):
                continue
            own = str(r.get('invalid_reason') or '').startswith('own play')
            if not (r['valid'] or own):
                continue
            text = items[r['group']].text
            if text not in seen:
                seen[text] = first_bad_game(text, plies)
            bad = seen[text]
            if (bad is None or bad > 40) != r['valid']:
                res['not_reproduced'].append([m, r['group'], r['valid'], bad])
            res['rows'].append([m, r['group'], bool(r['valid']), bad])
    res['texts'], res['seconds'] = len(seen), round(time.time() - start)
    json.dump(res, open(os.path.join(out, game + '.json'), 'w'))
    working = {n: sum(b is None or b > n for _m, _g, _v, b in res['rows']) for n in COUNTS}
    print(game, 'texts', len(seen), 'rows', len(res['rows']), 'working at', working, 'not reproduced',
          len(res['not_reproduced']), res['seconds'], 's', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
