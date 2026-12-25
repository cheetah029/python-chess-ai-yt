"""Every older alternative that still applies, screened on the FINAL V2.3 (#648, 2026-12-25).

    python tools/plan/v23audit/final_screen.py list
    python tools/plan/v23audit/final_screen.py run OUT_DIR CACHE_DIR VARIANT
    python tools/plan/v23audit/final_screen.py summary OUT_DIR OUT.json

The sweep (tools/sweep3c) ran most alternatives on 12k. Here each is applied to lgref_v23_c3f12l and run at
seed 0 on 205 inputs: the 11 development games of at most 90 statements that group in under 3 s, with their
17 rewrites, and the 7 larger originals. Source edits were recorded with 12k's line numbers, so each is
looked up by its text: it must occur within 60 lines of the old place, the nearest one is taken, and an edit
whose text is gone is reported as 'replaced' (the order-free amendment rewrote that step).
"""
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
SMALL = ('nim', 'tictactoe', 'corridor', 'montyhall', 'kriegtictactoe', 'light_cycles_3p', 'dropthree',
         'breakthrough', 'tricks_mini', 'breakthrough5', 'othello4')
LARGE = ('kriegmnk_5_5_4', 'connect_four', 'dobutsu_shogi', 'drop_shogi_mini', 'peg_solitaire', 'race_dice',
         'homestead')
#: Alternatives to steps the amendment replaced (statement ids, start order, symmetry, ties by hash, runs and
#: share, families, aliases, plumbing ties, the two bugs), and combinations of those: decided in the
#: amendment's own comparisons. subjparts_3 and slotclass_3 are adopted (3 and 4).
REPLACED = re.compile(r'^(runs_|share_|co_|combo_|pc_|pa_|pb_|pab_|cl2b|abl_|cg_|r32|r16|att_|gg_|alias_|bridge_|bug|'
                      r'fam_|compose_canon|c11p_|fluent_ns|i1_|i1b_|i33_|i86_|i88_|a2_|slotclass_3|subjparts_3|'
                      r'opt_tie_keys_text)')
#: These act after the consensus, so its counts can be shared.
AFTER = re.compile(r'^(base$|heads_|definitions_|pool_tie_to|family_|opt_|tie_eps|link_|lone_|a9_|split_|i5[4568]_|i60_|i67_|i68_|i7[1259]_|i92_|i9[689]|i102|'
                   r'majority_ge|token_)')


#: The amendment's own settings, chosen before the pair averaging was corrected: name -> (constant, value) list.
OWN = {'o_r%d_t%s' % (r, t): [('RUNS', r), ('SHARE', t)] for r in (16, 32, 64) for t in (0.8, 0.85, 0.9, 0.95, 1.0)
       if (r, t) != (32, 0.95)}
OWN.update({'o_start%d' % n: [('START_ROUNDS', n)] for n in (1, 3, 6)})
OWN.update({'o_subject%d' % n: [('SUBJECT_FLOOR', n)] for n in (2, 3, 5)})
OWN.update({'o_parts%d' % n: [('PARTS_FLOOR', n)] for n in (2, 4)})
#: How the counts of like pairs are combined: the mean (V2.3), none, the smallest, the largest.
SYM = ('o_sym_none', 'o_sym_min', 'o_sym_max')
#: new_choices.py's one-function replacements.
CHOICES = ('heads_max', 'heads_min', 'heads_sum', 'heads_no_variables', 'heads_name_only', 'definitions_actions_first',
           'pool_tie_to_group', 'family_any', 'family_two_actions', 'family_narrow')


def names():
    from tools.sweep3c import variants
    return ['base'] + list(OWN) + list(SYM) + list(CHOICES) + [k for k in variants.build() if not REPLACED.match(k)]


def own(name):
    """Apply one of the amendment's alternatives; a short note."""
    from lgref.identify import v23_order as o
    if name in OWN:
        for const, value in OWN[name]:
            setattr(o, const, value)
        return str(OWN[name])
    if name in CHOICES:
        import new_choices
        new_choices.patch(name)
        return name
    if name == 'o_sym_none':
        o.symmetrize = lambda together, nodes: together
        return name
    pick = {'o_sym_min': min, 'o_sym_max': max}[name]

    def symmetrize(together, nodes):
        of, best = o.pair_classes(nodes), {}
        for pair, c in of.items():
            got = together.get(pair, 0)
            best[c] = pick(best[c], got) if c in best else got
        return type(together)({p: best[c] for p, c in of.items() if best[c]})
    o.symmetrize = symmetrize
    return name


def relocate(spec):
    """The spec with each source edit at the line that holds its text now; None if the text is gone."""
    import importlib
    out = []
    for kind, name, value in spec:
        if kind == 'src':
            mod, line = name.rsplit(':', 1)
            lines = open(importlib.import_module(mod).__file__).read().split('\n')
            old, near = value[0].split('\n')[0], []
            for i, text in enumerate(lines, 1):
                if old in text and '\n'.join(lines[i - 1:]).split(old, 1)[1:] and value[0] in '\n'.join(
                        lines[i - 1:i + value[0].count('\n') + 1]):
                    near.append((abs(i - int(line)), i))
            if not near or min(near)[0] > 90:
                return None
            name = '%s:%d' % (mod, min(near)[1])
        out.append((kind, name, value))
    return out


def run(folder, cache, name):
    from lgref.bench import experiments as ex
    from lgref.identify import v2
    from tools.sweep3c import variants
    rec, path = {'variant': name, 'cells': {}}, os.path.join(folder, name + '.json')
    if name in OWN or name in SYM or name in CHOICES:
        rec['applied'] = own(name)
    elif name != 'base':
        spec = relocate(variants.get(name))
        if spec is None:
            json.dump(dict(rec, replaced=True), open(path, 'w'))
            return print(name, 'replaced')
        try:
            rec['applied'] = variants.apply(spec)
        except (AssertionError, ValueError, KeyError, AttributeError) as e:
            json.dump(dict(rec, failed=repr(e)), open(path, 'w'))
            return print(name, 'could not be applied:', repr(e)[:200])
    if AFTER.match(name):
        import older_methods
        os.makedirs(cache, exist_ok=True)
        v2.co_assignment = older_methods.cached(v2.co_assignment, cache, {'hit': 0, 'miss': 0})
    import invariance_property as ip
    start, plain, seen = time.time(), ex.grouping_for, []

    def grouping_for(method, nodes, seed, **kw):
        g = plain(method, nodes, seed, **kw)
        at = {n.node_id: n.index for n in nodes}
        seen.append(sorted(sorted(at[s] for s in x) for x in g.groups if x))
        return g
    ex.grouping_for = grouping_for
    try:
        for game in SMALL:
            del seen[:]
            rows = ex.invariance_rows([game], ['lgref_v23_c3f12l'], seeds=(0,), rewrite_names=list(ip.REWRITES_17))
            rec['cells'][game + '|original'] = [seen[0], 1.0]
            for r, g in zip(rows, seen[1:]):
                rec['cells'][game + '|' + r['rewrite']] = [g, r['f1']]
        for game in LARGE:
            del seen[:]
            grouping_for('lgref_v23_c3f12l', ex._nodes(game), 0)
            rec['cells'][game + '|original'] = [seen[0], 1.0]
    except Exception as e:                      # noqa: BLE001  (an alternative that breaks the method)
        rec['failed'] = repr(e)
    rec['seconds'] = round(time.time() - start)
    json.dump(rec, open(path, 'w'))
    print(name, rec.get('failed', 'ok'), rec['seconds'], 's')


def summary(folder, out):
    base = json.load(open(os.path.join(folder, 'base.json')))['cells']
    res = {}
    for path in sorted(glob.glob(os.path.join(folder, '*.json'))):
        r = json.load(open(path))
        if r['variant'] == 'base':
            continue
        if r.get('replaced') or r.get('failed'):
            res[r['variant']] = {'not_run': r.get('failed') or 'the step was replaced'}
            continue
        c = r['cells']
        d = {k: c[k][1] - base[k][1] for k in base if not k.endswith('|original')}
        res[r['variant']] = {
            'inputs_changed': sum(c[k][0] != base[k][0] for k in base),
            'originals_changed': [k.split('|')[0] for k in base if k.endswith('|original') and c[k][0] != base[k][0]],
            'better': sum(x > 0.01 for x in d.values()), 'worse': sum(x < -0.01 for x in d.values()),
            'mean': round(sum(d.values()) / len(d), 5), 'worst': round(min(d.values()), 3),
            'one_statement_groups': sum(len(g) == 1 for k in base if k.endswith('|original') for g in c[k][0])
            - sum(len(g) == 1 for k in base if k.endswith('|original') for g in base[k][0])}
    json.dump({'inputs': len(base), 'variants': res}, open(out, 'w'), indent=1, sort_keys=True)
    for k, v in sorted(res.items(), key=lambda kv: -kv[1].get('mean', -9)):
        print(k, v)


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        print('\n'.join(names()))
    else:
        dict(run=run, summary=summary)[sys.argv[1]](*sys.argv[2:])
