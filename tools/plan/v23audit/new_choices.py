"""The order-free amendment's own choices that no sweep varied (#648): each alternative grouped on the
18 development originals (seed 0) and compared with V2.3 (12l), and checked for order effects on two
small games.

    python tools/plan/v23audit/new_choices.py OUT.json
    python tools/plan/v23audit/new_choices.py --rewrites OUT.json VARIANT CACHE_DIR [GAME ...]

--rewrites: one variant on the originals and the 17 rewrites at seed 0, with each input's groups (hashed)
and its invariance F1. The consensus counts are cached by their exact input and shared between variants;
START_CHANGED variants change what the consensus reads without changing its input, so they never use it.

Alternatives (each replaces one function of lgref.identify.v23_order or v23 in memory only):
- heads_max, heads_min, heads_sum: C11' ties by the best, the worst or the summed similarity of the
  group's conclusions, not the mean;
- heads_no_variables: two variables in the same place do not count as agreeing;
- heads_name_only: only the name concluded about (the fluent or relation) is compared;
- ranks_reversed: content ids count down instead of up; start_reversed: the start keys sort down;
- standard_reversed: the standard form's statements in the opposite order;
- representative_first: a rule read differently by several callers goes on as the smallest reading
  (by its exact normal form), not as written;
- the last older decisions without a variant, as one-line source edits: pool_tie_to_group (#69's `>`),
  strays_tie_stay (a stray tied on callers stays), definitions_count_only (round 6 without the users'
  actions), definitions_tie_hash (a full tie goes to the smallest hash, as before),
  round6_no_exclusions and round6_no_parts (how round 6 reads the rule keys), subject_all_mentioned
  (#55: a key carries every subject it names, not only a single one).
Nothing is adopted. No game is played.
"""
import json
import os
import random
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
import invariance_property as ip  # noqa: E402

SMALL = ('corridor', 'breakthrough')
REACHED = {'n': 0}


def _heads(combine, agree):
    def closest_heads(fragment, tied, groups, nodes):
        REACHED['n'] += 1
        by_id = {n.node_id: n for n in nodes}

        def head(node_id):
            raw = by_id[node_id].raw
            return raw[1] if isinstance(raw, tuple) and raw[0] == '<=' else raw
        mine = head(fragment)
        score = {j: combine([Fraction(*agree(mine, head(o))) for o in groups[j]]) for j in tied}
        return [j for j in tied if score[j] == max(score.values())]
    return closest_heads


def _mean(xs):
    return sum(xs) / len(xs)


def _names_only(a, b):
    """As v23_order._agreement, but two variables do not agree."""
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        pairs = [_names_only(x, y) for x, y in zip(a, b)]
        return sum(p for p, _ in pairs), sum(q for _, q in pairs)
    if isinstance(a, str) and isinstance(b, str):
        return int(a == b and not a.startswith('?')), 1
    return 0, 1


def _about(term):
    """The name a head concludes about: the fluent of next/init, the action of legal, else its relation."""
    if isinstance(term, tuple) and term[0] in ('next', 'init', 'true') and len(term) > 1:
        term = term[1]
    elif isinstance(term, tuple) and term[0] == 'legal' and len(term) > 2:
        term = term[2]
    return term[0] if isinstance(term, tuple) else term


#: variant -> (function of v2, the text to replace, its replacement); the text must occur exactly once
EDITS = {
    'pool_tie_to_group': ('pool_fragments', 'to_frag >= to_group', 'to_frag > to_group'),
    'strays_tie_stay': ('_strays', 'tied = [j for j in tied if len(groups[j]) == size]', 'tied = list(tied)'),
    'definitions_count_only': ('definitions_whole', 'if set(homes) & set(by_group):', 'if False:'),
    'definitions_tie_hash': ('definitions_whole', '                tied = []\n',
                             '                tied = [ranked[0][1]]\n'),
    'round6_no_exclusions': ('definitions_whole', 'exclusions=True, parts=True', 'exclusions=False, parts=True'),
    'round6_no_parts': ('definitions_whole', 'exclusions=True, parts=True', 'exclusions=True, parts=False'),
    'subject_all_mentioned': ('rule_keys', 'if len(mentioned) == 1 else None)',
                              "if len(mentioned) == 1 else ('+'.join(sorted(mentioned)) or None))"),
}


def edit(name):
    import inspect
    from lgref.identify import v2
    fn, old, new = EDITS[name]
    text = inspect.getsource(getattr(v2, fn))
    if text.count(old) != 1:
        raise ValueError('%s: %r occurs %d times in %s' % (name, old, text.count(old), fn))
    exec(compile(text.replace(old, new), 'edited ' + fn, 'exec'), v2.__dict__)  # nosec B102: this repo's code


def patch(name):
    from lgref.identify import v23, v23_order as o
    if name in EDITS:
        edit(name)
        return
    plain = {k: getattr(o, k) for k in ('_agreement', 'rank_ids', 'start_order', 'standard_form')}
    if name in ('heads_max', 'heads_min', 'heads_sum', 'base'):
        o.closest_heads = _heads({'heads_max': max, 'heads_min': min, 'heads_sum': sum, 'base': _mean}[name],
                                 plain['_agreement'])
    elif name == 'heads_no_variables':
        o.closest_heads = _heads(_mean, _names_only)
    elif name == 'heads_name_only':
        o.closest_heads = _heads(_mean, lambda a, b: (int(_about(a) == _about(b)), 1))
    elif name == 'ranks_reversed':
        def rank_ids(nodes):
            lab = o.slot_labels(nodes)
            width = len(str(max(len(nodes) - 1, 0)))
            ordered = sorted(nodes, key=lambda n: lab[n.index], reverse=True)
            return {n.index: 'n%0*d#%d' % (width, r, n.index) for r, n in enumerate(ordered)}
        o.rank_ids = rank_ids
    elif name == 'start_reversed':
        o.start_order = lambda nodes, seed: plain['start_order'](nodes, seed)[::-1]
    elif name == 'standard_reversed':
        def standard_form(forms):
            new, order = plain['standard_form'](forms)
            return new[::-1], order[::-1]
        o.standard_form = standard_form
    elif name == 'representative_first':
        def key(f):
            return repr(o.canonical_body(f[1], f[2:]) if f[0] == '<=' else f)

        def _representative(composed, written):
            if len({key(f) for f in composed}) > 1:
                REACHED['n'] += 1
            return min(composed, key=key)
        v23._representative = _representative
    else:
        raise ValueError(name)


NAMES = ('base', 'heads_max', 'heads_min', 'heads_sum', 'heads_no_variables', 'heads_name_only', 'ranks_reversed',
         'start_reversed', 'standard_reversed', 'representative_first') + tuple(EDITS)


def one(name):
    from ggp.infix import parse_infix
    from lgref.bench import catalog
    patch(name)
    rec = {'groups': {}, 'reached': {}, 'order_effects': 0, 'order_cases': 0}
    for game in ip.DEV:
        REACHED['n'] = 0
        forms = parse_infix(open(catalog.game_path(game), encoding='utf-8').read())
        base = ip.partition(forms, list(range(len(forms))))
        rec['groups'][game] = sorted(sorted(g) for g in base)
        rec['reached'][game] = REACHED['n']
        if game in SMALL:
            for kind in ('order', 'all'):
                for trial in range(3):
                    rng = random.Random('%s|%s|%d' % (game, kind, trial))  # nosec B311: a seeded trial
                    new, back = ip.TRANSFORMS[kind](forms, rng)
                    rec['order_cases'] += 1
                    rec['order_effects'] += bool(ip.differences(base, ip.partition(new, back)))
    return rec


#: variants that change the consensus runs' start, which the cache key does not hold
START_CHANGED = ('start_reversed',)


def rewrites_run(out, name, folder, games):
    import hashlib
    import older_methods
    from lgref.bench import experiments as ex
    from lgref.identify import v2
    patch(name)
    count = {'hit': 0, 'miss': 0}
    if name not in START_CHANGED:
        os.makedirs(folder, exist_ok=True)
        v2.co_assignment = older_methods.cached(v2.co_assignment, folder, count)
    plain, seen = ex.grouping_for, []

    def grouping_for(method, nodes, seed, **kw):
        g = plain(method, nodes, seed, **kw)
        at = {n.node_id: n.index for n in nodes}
        text = json.dumps(sorted(sorted(at[s] for s in x) for x in g.groups if x))
        seen.append(hashlib.sha256(text.encode('utf-8')).hexdigest()[:16])
        return g
    ex.grouping_for = grouping_for
    rec = {'variant': name, 'cells': {}}
    for game in games:
        t = time.time()
        del seen[:]
        rows = ex.invariance_rows([game], ['lgref_v23_c3f12l'], seeds=(0,), rewrite_names=list(ip.REWRITES_17))
        if len(seen) != len(rows) + 1:                   # the original once, then each rewrite
            raise ValueError('%d groupings for %d rows' % (len(seen), len(rows)))
        rec['cells'][game + '|original'] = [seen[0], 1.0]
        for h, r in zip(seen[1:], rows):
            rec['cells']['%s|%s' % (game, r['rewrite'])] = [h, r['f1']]
        print(name, game, count, '%.0fs' % (time.time() - t), flush=True)
        with open(out, 'w') as h:
            json.dump(rec, h)


def main(argv):
    if argv[0] == '--rewrites':
        rewrites_run(argv[1], argv[2], argv[3], argv[4:] or ip.DEV)
        return
    if len(argv) == 2:                  # one variant per process: the patches are never undone
        with open(argv[0], 'w') as h:
            json.dump(one(argv[1]), h)
        return
    import subprocess  # nosec B404: this script again
    out, base = {}, None
    for name in NAMES:
        t, part = time.time(), argv[0] + '.' + name
        subprocess.run([sys.executable, os.path.abspath(__file__), part, name], check=True)  # nosec B603
        r = json.load(open(part))
        os.remove(part)
        base = base or r['groups']
        out[name] = {'games': len(base), 'originals_differ': sorted(g for g in base if r['groups'][g] != base[g]),
                     'one_statement_groups': sum(len(x) == 1 for g in r['groups'].values() for x in g),
                     'reached_on': sorted(g for g, n in r['reached'].items() if n),
                     'order_effects': [r['order_effects'], r['order_cases']],
                     'groups': {g: r['groups'][g] for g in base if r['groups'][g] != base[g]}}
        print(name, {k: v for k, v in out[name].items() if k != 'groups'}, '%.0fs' % (time.time() - t), flush=True)
        with open(argv[0], 'w') as h:
            json.dump(out, h, sort_keys=True)


if __name__ == '__main__':
    main(sys.argv[1:])
