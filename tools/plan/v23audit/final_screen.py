"""Every older alternative that still applies, screened on the FINAL V2.3 (#648, 2026-12-25).

    python tools/plan/v23audit/final_screen.py list
    python tools/plan/v23audit/final_screen.py run OUT_DIR CACHE_DIR VARIANT
    python tools/plan/v23audit/final_screen.py summary OUT_DIR OUT.json
    python tools/plan/v23audit/final_screen.py seeds OUT_DIR CACHE_DIR VARIANT BASE_ROWS_DIR [small|large]
    python tools/plan/v23audit/final_screen.py verdicts OUT_DIR BASE_ROWS_DIR OUT.json
    python tools/plan/v23audit/final_screen.py under CACHE_DIR VARIANT SCRIPT [ARGS]

The sweep (tools/sweep3c) ran most alternatives on 12k. Here each is applied to lgref_v23_c3f12l and run at
seed 0 on 205 inputs: the 11 development games of at most 90 statements that group in under 3 s, with their
17 rewrites, and the 7 larger originals. Source edits were recorded with 12k's line numbers, so each is moved by an
exact diff from that commit (SWEPT); an edit whose line was rewritten since is reported as 'replaced'. (Until
2026-12-25 03:55 the nearest line with the same text was taken instead: 8 alternatives were wrongly reported as
replaced and 3 were applied to a wrong line. Those 11 were rerun.)

'seeds' is the full rewording test for an alternative the screen leaves ahead: five seeds, the small games first
and the seven large ones only if it is still ahead. A cell counts as better or worse only when all five scores of
one side are above all five of the other. BASE_ROWS_DIR holds V2.3's own five-seed records (inv_GAME.json).
"""
import difflib
import functools
import glob
import json
import os
import re
import subprocess  # nosec B404
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]
#: The commit whose line numbers the sweep's source edits use (12k's first freeze).
SWEPT = 'e3e9d35'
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
OWN.update({'o_parts%d' % n: [('PARTS_FLOOR', n)] for n in (1, 2, 4)})
#: How the counts of like pairs are combined: the mean (V2.3), none, the smallest, the largest.
#: 'o_next_head' is i4_next_head on the rewritten step: a fluent write or start value defines `next` or `init`,
#: not its fluent.
SYM = ('o_next_head', 'o_sym_none', 'o_sym_min', 'o_sym_max', 'o_mirror_none', 'o_mirror_end')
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
    if name.startswith('rw_'):          # all five link weights at once, each times 2 to a power drawn from [-1, 1]
        import random
        from lgref.identify import v2
        rng = random.Random(int(name[3:]))
        new = {k: round(w * 2 ** rng.uniform(-1, 1), 3) if w else w for k, w in v2.WEIGHTS.items()}
        v2.WEIGHTS.update(new)
        return str(new)
    if name.startswith('z_'):
        import last_fixes
        last_fixes.patch(name)
        return name
    if name.startswith('x_'):
        import fixes
        fixes.patch(name)
        return name
    if name.startswith('t_'):
        import smaller_tradeoffs
        smaller_tradeoffs.patch(name)
        return name
    if name == 'o_next_head':
        text = "self.head_predicate = ('fluent:' + name) if _order_free() else name"
        with open(os.path.join(REPO, 'lgref/identify/clauses.py')) as h:
            lines = [i for i, x in enumerate(h.read().split('\n'), 1) if text in x]
        assert len(lines) == 2, lines
        from tools.sweep3c import variants
        return variants.apply([('src', 'lgref.identify.clauses:%d' % i, (text, 'self.head_predicate = %r' % new))
                               for i, new in zip(lines, ('next', 'init'))])
    if name == 'o_sym_none':
        o.symmetrize = lambda together, nodes: together
        return name
    if name.startswith('o_mirror'):             # mirror-image groups stay apart, or are joined only at the end
        from lgref.identify import v2
        join, whole = o.join_mirrors, v2.definitions_whole
        o.join_mirrors = lambda parts, nodes: parts
        if name == 'o_mirror_end':
            v2.definitions_whole = lambda groups, nodes, *a, **k: [
                type(groups[0])(g) for g in join(whole(groups, nodes, *a, **k), nodes)]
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


@functools.lru_cache(None)
def line_map(mod):
    """(the module's lines at commit SWEPT, {line there: line now}), both counted from 1, from an exact diff."""
    path = mod.replace('.', '/') + '.py'
    old = subprocess.run(['git', 'show', SWEPT + ':' + path], cwd=REPO, check=True, capture_output=True,  # nosec
                         text=True).stdout.split('\n')
    with open(os.path.join(REPO, path)) as h:
        new = h.read().split('\n')
    at = {}
    for i, j, n in difflib.SequenceMatcher(None, old, new, autojunk=False).get_matching_blocks():
        at.update((i + k + 1, j + k + 1) for k in range(n))
    return old, at


def relocate(spec):
    """The spec with each source edit moved to where its line is now; None if a line it edits was rewritten."""
    out = []
    for kind, name, value in spec:
        if kind == 'src':
            mod, line = name.rsplit(':', 1)
            old, at = line_map(mod)
            assert value[0].split('\n')[0] in old[int(line) - 1], (name, value[0])
            if int(line) not in at:
                return None
            name = '%s:%d' % (mod, at[int(line)])
        out.append((kind, name, value))
    return out


def losing(cells, base):
    """An alternative is stopped once at least 5 more cells are worse than better (by 0.01) and its mean is
    negative: it cannot be adopted, and the rest of its inputs would only say by how much it loses."""
    d = [cells[k][1] - base[k][1] for k in cells if not k.endswith('|original')]
    return sum(x < -0.01 for x in d) - sum(x > 0.01 for x in d) >= 5 and sum(d) < 0


def prepare(rec, cache):
    """Apply rec's alternative in this process; False (with the reason in rec) if it cannot be."""
    from lgref.identify import v2
    from tools.sweep3c import variants
    name = rec['variant']
    if name in OWN or name in SYM or name in CHOICES or name.startswith(('t_', 'x_', 'rw_', 'z_')):
        rec['applied'] = own(name)
    elif name != 'base':
        spec = relocate(variants.get(name))
        if spec is None:
            rec['replaced'] = True
            return False
        try:
            rec['applied'] = variants.apply(spec)
        except (AssertionError, ValueError, KeyError, AttributeError) as e:
            rec['failed'] = repr(e)
            return False
    if AFTER.match(name) or name.startswith(('x_', 'z_')) or (name.startswith('t_') and 't_carry' not in name and 't_no_sees' not in name):
        import older_methods
        os.makedirs(cache, exist_ok=True)
        v2.co_assignment = older_methods.cached(v2.co_assignment, cache, {'hit': 0, 'miss': 0})
    return True


def run(folder, cache, name):
    from lgref.bench import experiments as ex
    rec, path = {'variant': name, 'cells': {}}, os.path.join(folder, name + '.json')
    if not prepare(rec, cache):
        json.dump(rec, open(path, 'w'))
        return print(name, 'not run:', rec.get('failed', 'replaced')[:200])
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
            if name != 'base' and losing(rec['cells'], json.load(open(os.path.join(folder, 'base.json')))['cells']):
                rec['stopped_after'] = game
                break
        for game in LARGE if 'stopped_after' not in rec else ():
            del seen[:]
            grouping_for('lgref_v23_c3f12l', ex._nodes(game), 0)
            rec['cells'][game + '|original'] = [seen[0], 1.0]
    except Exception as e:                      # noqa: BLE001  (an alternative that breaks the method)
        rec['failed'] = repr(e)
    rec['seconds'] = round(time.time() - start)
    json.dump(rec, open(path, 'w'))
    print(name, rec.get('failed', 'ok'), rec['seconds'], 's')


def base_scores(folder):
    """{(game, rewrite): {seed: score}} of V2.3 itself."""
    out = {}
    for path in glob.glob(os.path.join(folder, 'inv_*.json')):
        for r in json.load(open(path))['rows']:
            out.setdefault((r['game'], r['rewrite']), {})[r['seed']] = r['f1']
    return out


def tally(cells, base):
    """Cells better, worse and the mean difference; cells is {(game, rewrite): {seed: score}}."""
    better, worse, diffs = [], [], {}
    for k, got in cells.items():
        a, b = [got[s] for s in sorted(got)], [base[k][s] for s in sorted(got)]
        if min(a) > max(b):
            better.append('|'.join(k))
        elif max(a) < min(b):
            worse.append('|'.join(k))
        diffs['|'.join(k)] = sum(a) / len(a) - sum(b) / len(b)
    return {'cells': len(cells), 'better': sorted(better), 'worse': sorted(worse),
            'mean': sum(diffs.values()) / len(diffs), 'diffs': {k: round(v, 5) for k, v in diffs.items() if v}}


def seeds(folder, cache, name, base_dir, which='all'):
    from lgref.bench import experiments as ex
    rec, path = {'variant': name, 'rows': []}, os.path.join(folder, name + '.json')
    base, cells, start = base_scores(base_dir), {}, time.time()
    if not prepare(rec, cache):
        raise SystemExit('%s cannot be applied: %s' % (name, rec))
    import invariance_property as ip
    games = {'all': SMALL + LARGE, 'small': SMALL, 'large': LARGE}[which]
    for i, game in enumerate(games):
        if which == 'all' and i == len(SMALL):
            t = tally(cells, base)
            if len(t['better']) <= len(t['worse']) or t['mean'] < 0:
                rec['stopped_after'] = 'the small games'
                break
        for r in ex.invariance_rows([game], ['lgref_v23_c3f12l'], seeds=(0, 1, 2, 3, 4),
                                    rewrite_names=list(ip.REWRITES_17)):
            rec['rows'].append([game, r['rewrite'], r['seed'], r['f1']])
            cells.setdefault((game, r['rewrite']), {})[r['seed']] = r['f1']
        t = tally(cells, base)
        print(name, game, len(t['better']), len(t['worse']), '%+.5f' % t['mean'], round(time.time() - start), 's',
              flush=True)
        if len(t['worse']) - len(t['better']) >= 5 and t['mean'] < 0:
            rec['stopped_after'] = game
            break
    rec['seconds'] = round(time.time() - start)
    json.dump(rec, open(path, 'w'))
    print(name, 'done', rec.get('stopped_after', which + ' games'))


def under(cache, name, script, *args):
    """Run another script of this repo (the order test, a Royal Chess dump) with the alternative switched on."""
    import runpy
    rec = {'variant': name}
    if not prepare(rec, cache):
        raise SystemExit('%s cannot be applied: %s' % (name, rec))
    sys.argv = [script] + list(args)
    runpy.run_path(script, run_name='__main__')


def verdicts(folder, base_dir, out):
    base, res = base_scores(base_dir), {}
    for path in sorted(glob.glob(os.path.join(folder, '*.json'))):
        r, cells = json.load(open(path)), {}
        for game, rewrite, seed, f1 in r['rows']:
            cells.setdefault((game, rewrite), {})[seed] = f1
        res[r['variant']] = dict(tally(cells, base), stopped_after=r.get('stopped_after'))
    json.dump(res, open(out, 'w'), indent=1, sort_keys=True)
    for k, v in sorted(res.items(), key=lambda kv: -kv[1]['mean']):
        print('%-28s %3d cells  %2d better %2d worse  mean %+.5f  %s' % (
            k, v['cells'], len(v['better']), len(v['worse']), v['mean'], v['stopped_after'] or 'finished'))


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
        seen = [k for k in base if k in c]
        d = {k: c[k][1] - base[k][1] for k in seen if not k.endswith('|original')}
        res[r['variant']] = {
            'inputs_changed': sum(c[k][0] != base[k][0] for k in seen),
            'originals_changed': [k.split('|')[0] for k in seen if k.endswith('|original') and c[k][0] != base[k][0]],
            'better': sum(x > 0.01 for x in d.values()), 'worse': sum(x < -0.01 for x in d.values()),
            'mean': round(sum(d.values()) / len(d), 5), 'worst': round(min(d.values()), 3),
            'one_statement_groups': sum(len(g) == 1 for k in seen if k.endswith('|original') for g in c[k][0])
            - sum(len(g) == 1 for k in seen if k.endswith('|original') for g in base[k][0]),
            'stopped_after': r.get('stopped_after')}
    json.dump({'inputs': len(base), 'variants': res}, open(out, 'w'), indent=1, sort_keys=True)
    for k, v in sorted(res.items(), key=lambda kv: -kv[1].get('mean', -9)):
        print(k, v)


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        print('\n'.join(names()))
    else:
        dict(run=run, summary=summary, seeds=seeds, verdicts=verdicts, under=under)[sys.argv[1]](*sys.argv[2:])
