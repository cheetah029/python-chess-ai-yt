"""The removal check of the alternatives still ahead of the final V2.3 on rewording (#648, 2026-12-25).

    python alt_removal.py groups VARIANT OUT_DIR SCREEN_DIR CACHE_DIR   (in a tree that has V2.3)
    python alt_removal.py play GAME OUT_DIR CACHE_DIR [VARIANT ...]     (in the removal check's own tree)
    python alt_removal.py score OUT_DIR OUT.json                        (in a tree that has V2.3)

`groups` groups, at seed 0, V2.3 itself (VARIANT `base`, with V2.2) on every development game, and an alternative on
the games whose groups it changes (SCREEN_DIR, the screen's records); the groups must equal the screen's. `play` plays
each game's removals, each different text once. `score` compares every alternative with V2.3, and both with V2.2, in the
declared measure (working removals first), rule by rule. Nothing is capped.
"""
import collections
import glob
import json
import os
import sys

M, V22 = 'lgref_v23_c3f12l', 'lgref_v22'


def record(g, nodes):
    at = {n.node_id: n.index for n in nodes}
    return {'groups': sorted(sorted(at[s] for s in x) for x in g.groups if x),
            'setup': sorted(at[s] for s in (g.info.get('setup') or ()))}


def groups(name, out, screen, cache):
    import final_screen as fs
    from lgref.bench import experiments as ex
    rec = {'variant': name}
    cells = json.load(open(os.path.join(screen, name + '.json')))['cells']
    base = json.load(open(os.path.join(screen, 'base.json')))['cells']
    if not fs.prepare(rec, cache):
        raise SystemExit('%s cannot be applied: %s' % (name, rec))
    res = {}
    for game in fs.SMALL + fs.LARGE:
        k = game + '|original'
        if name != 'base' and cells[k][0] == base[k][0]:
            continue
        nodes = ex._nodes(game)
        got = record(ex.grouping_for(M, nodes, 0), nodes)
        if got['groups'] != sorted(sorted(g) for g in cells[k][0]):
            raise ValueError('%s: the groups of %s are not the screen\'s' % (name, game))
        res[game] = {name: got}
        if name == 'base':
            res[game][V22] = record(ex.grouping_for(V22, nodes, 0), nodes)
    json.dump(res, open(os.path.join(out, 'groups_%s.json' % name), 'w'))
    print(name, len(res), 'games differ')


def play(game, out, cache, *only):
    import split_variants as sv
    from lgref.bench import experiments as ex, v22_display as vd
    key = os.path.basename(glob.glob(os.path.join(cache, 'refs_%s_*' % game))[0])[len('refs_%s_' % game):-7]
    vd.cache_key, vd.PROCEDURES = (lambda g, t: key), ('ownership',)
    nodes, todo = ex._nodes(game), {}
    for name in ['base'] + sorted(os.path.basename(p)[7:-5] for p in glob.glob(os.path.join(out, 'groups_*.json'))):
        if name == 'base' or not only or name in only:
            todo.update(json.load(open(os.path.join(out, 'groups_%s.json' % name))).get(game, {}))
    for name, rec in todo.items():
        path = os.path.join(out, 'rows_%s__%s.json' % (game, name))
        if not os.path.exists(path):
            rows, setup = vd.game_rows(game, {name: sv.Groups(rec, nodes)}, cache)
            json.dump({'setup': {game: setup}, 'rows': rows}, open(path + '.part', 'w'), default=list)
            os.replace(path + '.part', path)
            print(game, name, setup['removals_evaluated'], 'played', setup['seconds'], 's', flush=True)


def score(out, dest):
    from lgref.bench import removal_touching as rt
    sizes, res = json.load(open('docs/paper-a/runs/reference_sizes_dev.json')), {}
    load = lambda game, name: json.load(open(os.path.join(out, 'rows_%s__%s.json' % (game, name))))  # noqa: E731
    for path in sorted(glob.glob(os.path.join(out, 'groups_*.json'))):
        name, games = os.path.basename(path)[7:-5], json.load(open(path))
        if name == 'base':
            continue
        r = res[name] = {'won': [], 'lost': [], 'pending': [], 'won_v22': 0, 'lost_v22': 0, 'base_won_v22': 0,
                         'base_lost_v22': 0, 'one_statement_groups': 0}
        for game in games:
            base = json.load(open(os.path.join(out, 'groups_base.json')))[game]['base']
            r['one_statement_groups'] += (sum(len(g) == 1 for g in games[game][name]['groups'])
                                          - sum(len(g) == 1 for g in base['groups']))
            try:
                a, b, c = load(game, name), load(game, 'base'), load(game, V22)
            except IOError:
                r['pending'].append(game)
                continue
            if not a['setup'][game]['changes'] == b['setup'][game]['changes'] == c['setup'][game]['changes']:
                raise ValueError('reference changes differ: ' + game)
            rec, st = {'setup': a['setup'], 'rows': a['rows'] + b['rows'] + c['rows']}, rt.rule_statements(game)

            def against(x, y):
                return rt.score(rec, x, y, game, 'working_first', st, procedure='ownership', sizes=sizes.get(game))
            for rule, x in against(name, 'base')['rules'].items():
                if x:
                    r['won' if x == 1 else 'lost'].append([game, rule])
            for x, tag in ((name, ''), ('base', 'base_')):
                d = against(x, V22)
                r[tag + 'won_v22'] += d['wins']
                r[tag + 'lost_v22'] += d['losses']
    json.dump(res, open(dest, 'w'), indent=1, sort_keys=True)
    for name, r in sorted(res.items(), key=lambda kv: len(kv[1]['lost'])):
        print('%-24s won %2d lost %2d | one-statement %+d | lost in %s | pending %s' % (
            name, len(r['won']), len(r['lost']), r['one_statement_groups'],
            dict(collections.Counter(g for g, _ in r['lost'])), r['pending']))


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    dict(groups=groups, play=play, score=score)[sys.argv[1]](*sys.argv[2:])
