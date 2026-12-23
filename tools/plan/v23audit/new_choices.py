"""The order-free amendment's own choices that no sweep varied (#648): each alternative grouped on the
18 development originals and their 17 rewrites (seed 0) and compared with V2.3 (12l).

    python tools/plan/v23audit/new_choices.py RUNS_DIR OUT.json          (the committed summary)
    python tools/plan/v23audit/new_choices.py --rewrites OUT.json VARIANT CACHE_DIR [GAME ...]
        [--seeds N] [--only REWRITE,...]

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
- standard_opposite: its statements and its names both in the opposite order;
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
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
import invariance_property as ip  # noqa: E402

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
    'definitions_count_only': ('definitions_whole', ' and not order_free:', ' and False:'),
    # families (#653): 1b373b4 asks for two actions; family_any is 8cf9d2d, family_narrow drops a one-action
    # class only when its statements have conditions besides the action
    'family_any': ('action_families', 'if v23_order.active() and len(set()', 'if False and len(set()'),
    'family_narrow': ('action_families', '(actions[m] for m in members))) < 2:',
                      '(actions[m] for m in members))) < 2 \\\n                and any(_has_other_conditions(n.raw)'
                      ' for n in nodes if n.node_id in members):'),
    'definitions_actions_first': ('definitions_whole', ' and not order_free:', ':'),
    'definitions_tie_hash': ('definitions_whole', '                tied = []\n',
                             '                tied = [ranked[0][1]]\n'),
    'round6_no_exclusions': ('definitions_whole', 'exclusions=True, parts=True', 'exclusions=False, parts=True'),
    'round6_no_parts': ('definitions_whole', 'exclusions=True, parts=True', 'exclusions=True, parts=False'),
    'subject_all_mentioned': ('rule_keys', 'if len(mentioned) == 1 else None)',
                              "if len(mentioned) == 1 else ('+'.join(sorted(mentioned)) or None))"),
}


def _has_other_conditions(raw):
    return any(not (isinstance(g, tuple) and g[0] == 'does') for g in raw[2:]) if raw[0] == '<=' else False


def edit(name):
    from lgref.identify import v2
    v2.__dict__['_has_other_conditions'] = _has_other_conditions
    source_edit(*EDITS[name])


def source_edit(fn, old, new):
    import inspect
    from lgref.identify import v2
    text = inspect.getsource(getattr(v2, fn))
    if text.count(old) != 1:
        raise ValueError('%r occurs %d times in %s' % (old, text.count(old), fn))
    exec(compile(text.replace(old, new), 'edited ' + fn, 'exec'), v2.__dict__)  # nosec B102: this repo's code


def patch(name):
    """Apply a variant; 'a+b' applies both. slotN: the subject slot needs N constants (slot_floor.py);
    partsN: a helper is split by subject only with N different subjects (V2.3: 2)."""
    for part in name.split('+'):
        if part[:4] == 'slot' and part[4:].isdigit():
            import slot_floor
            slot_floor.set_floor(int(part[4:]))
        elif part[:5] == 'parts' and part[5:].isdigit():
            from lgref.identify import v23_order
            v23_order.PARTS_FLOOR = int(part[5:])
        elif part in ('roles_all', 'roles_only', 'roles_small'):
            roles_to_setup(part)
        else:
            patch_one(part)


def roles_to_setup(rule):
    """Where role facts go (#645, i52). roles_all: always the setup group, with the init statements (C8).
    roles_only: a finished group that holds nothing but role facts joins the setup group, which extends
    12k's step for a lone role fact to any number. roles_small: a role fact in a finished group of
    fewer than 3 joins the setup group."""
    from lgref.identify import v23_lone
    if rule == 'roles_all':
        source_edit('identify', "if n.head_kind == 'fluent_init')        # C8",
                    "if n.head_kind in ('fluent_init', 'role'))        # C8")
        return
    plain = v23_lone.place_lone

    def place_lone(nodes, groups, setup):
        groups, setup, moves = plain(nodes, groups, setup)
        role = {n.node_id for n in nodes if n.head_kind == 'role'}
        if not setup:
            return groups, setup, moves
        out, new = [], set(setup)
        for g in groups:
            go = set(g) & role if (len(g) < 3 if rule == 'roles_small' else set(g) <= role) else set()
            new |= go
            moves = moves + [(s, 'setup') for s in sorted(go)]
            if set(g) - go:
                out.append(type(g)(set(g) - go))
        return out, type(setup)(new), moves
    v23_lone.place_lone = place_lone


def patch_one(name):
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
    elif name == 'standard_opposite':          # statements AND names in the opposite order
        import re

        def standard_form(forms):
            new, order = plain['standard_form'](forms)
            top = {}

            def names(t):
                if isinstance(t, str):
                    if re.fullmatch(r'[rfo]:\d+', t):
                        top[t[0]] = max(top.get(t[0], 0), int(t[2:]))
                else:
                    for c in t:
                        names(c)
            names(tuple(new))
            most = max(top.values(), default=0)

            def flip(t):
                if isinstance(t, str):
                    return '%s%0*d' % (t[:2], len(t) - 2, most - int(t[2:])) if re.fullmatch(r'[rfo]:\d+', t) else t
                return tuple(flip(c) for c in t)
            return [flip(f) for f in new][::-1], order[::-1]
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
         'start_reversed', 'standard_reversed', 'standard_opposite',
         'representative_first') + tuple(e for e in EDITS if e not in ('definitions_actions_first', 'family_any',
                                                                       'family_narrow'))


#: variants that change the consensus runs' start, which the cache key does not hold
START_CHANGED = ('start_reversed',)


def rewrites_run(out, name, folder, games, seeds=1, names=ip.REWRITES_17):
    import hashlib
    import older_methods
    from lgref.bench import experiments as ex
    from lgref.identify import v2
    patch(name)
    count = {'hit': 0, 'miss': 0}
    if not set(name.split('+')) & set(START_CHANGED):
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
        rows = ex.invariance_rows([game], ['lgref_v23_c3f12l'], seeds=tuple(range(seeds)), rewrite_names=list(names))
        if len(seen) != len(rows) + seeds:                 # each seed's original once, at the first rewrite
            raise ValueError('%d groupings for %d rows' % (len(seen), len(rows)))
        firsts, after = seen[:2 * seeds], seen[1:2 * seeds:2] + seen[2 * seeds:]
        rec['cells'][game + '|original'] = [firsts[0], 1.0] if seeds == 1 else [firsts[::2], [1.0] * seeds]
        for h, r in zip(after, rows):
            key = '%s|%s' % (game, r['rewrite'])
            if seeds == 1:
                rec['cells'][key] = [h, r['f1']]
            else:
                cell = rec['cells'].setdefault(key, [[], []])
                cell[0].append(h)
                cell[1].append(r['f1'])
        print(name, game, count, '%.0fs' % (time.time() - t), flush=True)
        with open(out, 'w') as h:
            json.dump(rec, h)


def main(argv):
    if argv[0] == '--rewrites':
        rest, seeds, names = argv[4:], 1, ip.REWRITES_17
        if '--seeds' in rest:
            i = rest.index('--seeds')
            seeds, rest = int(rest[i + 1]), rest[:i] + rest[i + 2:]
        if '--only' in rest:
            i = rest.index('--only')
            names, rest = rest[i + 1].split(','), rest[:i] + rest[i + 2:]
        rewrites_run(argv[1], argv[2], argv[3], rest or ip.DEV, seeds, names)
        return
    folder, out = argv
    base = json.load(open(os.path.join(folder, 'base.json')))['cells']
    if len(base) != 18 * 18:
        raise ValueError('the base run has %d of 324 inputs' % len(base))
    res = {}
    for name in NAMES[1:]:
        if not os.path.exists(os.path.join(folder, name + '.json')):
            print('not run:', name)
            continue
        got = json.load(open(os.path.join(folder, name + '.json')))['cells']
        if set(got) != set(base):
            print('not finished: %s (%d inputs)' % (name, len(got)))
            continue
        differ = sorted(k for k in base if got[k][0] != base[k][0])
        rewords = [k for k in base if not k.endswith('|original')]
        d = {k: got[k][1] - base[k][1] for k in rewords}
        res[name] = {
            'games': 18, 'originals_differ': [k.split('|')[0] for k in differ if k.endswith('|original')],
            'inputs_differ': [len(differ), len(base)], 'inputs': differ,
            'invariance_seed0': {'cells': len(d), 'better': sum(x > 0.01 for x in d.values()),
                                 'worse': sum(x < -0.01 for x in d.values()),
                                 'mean': round(sum(d.values()) / len(d), 5)}}
        print(name, res[name]['originals_differ'], res[name]['inputs_differ'], res[name]['invariance_seed0'])
    with open(out, 'w', encoding='utf-8') as h:
        json.dump(res, h, indent=1, sort_keys=True)
        h.write('\n')


if __name__ == '__main__':
    main(sys.argv[1:])
