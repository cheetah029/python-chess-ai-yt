"""Do the removal check and the pair check depend on the reference sheets? (docs/paper-a/sheet-robustness.md)

The sheets are an answer key, not a setting: nothing here chooses anything. For each version V2.3 is compared with:
- noise: `share` of each game's labelled statements, at least one, move to another rule of the same sheet
  (drawn with the frequency of the rules on the other statements); DRAWS draws, the same for every version;
- leave one rule out, and leave one game out (nothing else changes);
- the declared reading of these (`holds`): true, false, or null where the margin is 0 and there is no sign to keep.
What is counted: rules won minus rules lost (working_first), and right pairs minus wrong pairs, ours minus theirs.

usage (from the tree's root): python tools/plan/v23run/sheet_robustness.py OUT_DIR RESULT.json --split dev|test|heldout
           [--version METHOD] [--sizes FILE] [--games a,b] [--allow-missing]"""
import argparse
import json
import os
import random
import sys

sys.path[:0] = ['.', 'src']
SHARES = (0.05, 0.10, 0.20)
DRAWS = 1000


def noisy(labels, share, rng):
    """`labels` ({statement: frozenset of rules}) with `share` of the statements (at least one) moved to the rules
    of a random statement whose rules differ. A sheet with one rule set only is returned as it is."""
    items = sorted(labels)
    out = dict(labels)
    if len(set(labels.values())) < 2:
        return out
    for i in rng.sample(items, max(1, int(round(share * len(items))))):
        out[i] = labels[rng.choice([j for j in items if labels[j] != labels[i]])]
    return out


def members(labels):
    """{rule: set of statements}."""
    out = {}
    for i, rules in labels.items():
        for r in rules:
            out.setdefault(r, set()).add(i)
    return out


def outcomes(cands_a, cands_b, statements, sizes, rules):
    """{rule: +1 won, 0 tied, -1 lost} under working_first."""
    from lgref.bench import removal_touching as rt
    best = lambda c, r: rt.working_first(c.get(r, []), statements.get(r, set()), sizes)
    return {r: rt.compare(best(cands_a, r), best(cands_b, r)) for r in rules}


def pair_sets(groups, labels):
    """Pairs of labelled statements that share a group (each once)."""
    return {(i, j) for g in groups for i in g if i in labels for j in g if j in labels and i < j}


def pair_margin(only_a, only_b, labels):
    """(right - wrong) of ours minus theirs. Pairs that both have cancel, so only the differing ones are given."""
    value = lambda pairs: sum(1 if labels[i] & labels[j] else -1 for i, j in pairs)
    return value(only_a) - value(only_b)


def summary(base, draws):
    """The margin on the sheets as written, and over the draws: 2.5% and 97.5% points, share keeping the sign."""
    d = sorted(draws)
    sign = (base > 0) - (base < 0)
    return {'margin': base, 'low': d[int(.025 * len(d))], 'high': d[min(len(d) - 1, int(.975 * len(d)))],
            'keeps_sign': sum(((x > 0) - (x < 0)) == sign for x in d) / float(len(d))}


def leave_out(per_game):
    """`per_game`: {game: [value per item]}. Smallest and largest total with one item, or one game, left out."""
    total = sum(map(sum, per_game.values()))
    item = [total - v for vs in per_game.values() for v in vs]
    game = [total - sum(vs) for vs in per_game.values()]
    return {'rule_out': [min(item), max(item)] if item else None, 'game_out': [min(game), max(game)] if game else None}


def without_rule(labels, rule):
    """The sheet with one rule left out: its statements keep their other rules, or are no longer labelled."""
    return {i: rules - {rule} for i, rules in labels.items() if rules - {rule}}


def holds(part):
    """The declared reading of one check: does the comparison not depend on the sheets' details? None if there is no difference
    to keep (the margin is 0), else whether its sign is kept in at least 95% of the draws at 10% and in every leave-one-out."""
    margin = part['margin']
    if not margin:
        return None
    kept = lambda x: x * margin > 0
    return part['noise 0.1']['keeps_sign'] >= 0.95 and all(
        kept(x) for name in ('rule_out', 'game_out') for x in part.get(name) or ())


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('result')
    p.add_argument('--split', required=True)
    p.add_argument('--version')
    p.add_argument('--sizes')
    p.add_argument('--games')
    p.add_argument('--draws', type=int, default=DRAWS)
    p.add_argument('--allow-missing', action='store_true', help='leave out the removal check of games without a record, and say so')
    a = p.parse_args(argv)
    from lgref.bench import annotation, experiments as ex, final_verdict as fv, removal_touching as rt
    from lgref.bench import v22_display as vd
    fv.A, versions, _i, _e, games, _g = fv.configure(a.split, a.version)
    fv.VERSIONS = versions
    games = a.games.split(',') if a.games else games
    sizes = fv._load(a.sizes) if a.sizes else {}
    data, skipped = {}, []
    for g in games:
        labels = {r['index']: frozenset(r['rules']) for r in annotation.reference(g).rows if r['rules']}
        nodes = ex._nodes(g)
        idx = lambda s: int(s.split('#')[1])
        groups = {m: [[idx(s) for s in x] for x in ex.grouping_for(m, nodes, 0).groups]
                  for m in [fv.A] + list(versions.values())}
        pairs = {m: pair_sets(x, labels) for m, x in groups.items()}
        rec = None
        if g not in vd.NO_REMOVAL_GAMES:
            if all(os.path.exists(os.path.join(a.out, 'disp_%s_%s.json' % (g, m))) for m in [fv.A, *fv.removal_versions(g).values()]):
                rec = fv.display_record(a.out, g)
            else:
                skipped.append(g)
                if not a.allow_missing:
                    raise SystemExit('%s: a removal record is missing' % g)
        removal = None
        if rec:
            removal = {'sizes': rt.reference_sizes(rec, g, sizes.get(g)),
                       'rules': sorted({c['rule'] for c in rec['setup'][g]['changes'].values()}),
                       'cands': {m: rt.all_candidates(rec, m, g) for m in [fv.A, *fv.removal_versions(g).values()]}}
        data[g] = (labels, pairs, removal)

    def margins(draw=None, share=None):
        """{version: ({game: outcomes}, {game: pair margin})}, on the sheets as written or on one noisy draw."""
        out = {n: ({}, {}) for n in versions}
        for g, (labels, pairs, removal) in data.items():
            lab = labels if draw is None else noisy(labels, share, random.Random('%s %s %d' % (g, share, draw)))
            st = members(lab)
            for n, m in versions.items():
                if removal and m in removal['cands']:
                    o = outcomes(removal['cands'][fv.A], removal['cands'][m], st, removal['sizes'], removal['rules'])
                    out[n][0][g] = list(o.values())
                out[n][1][g] = pair_margin(pairs[fv.A] - pairs[m], pairs[m] - pairs[fv.A], lab)
        return out

    total = lambda per: sum(map(sum, per.values()))
    base = margins()
    res = {'split': a.split, 'version': fv.A, 'draws': a.draws, 'no_removal_record': skipped, 'versions': {}}
    for n in versions:
        rem, prs = base[n]
        res['versions'][n] = {'removal': dict(leave_out(rem), margin=total(rem)),
                              'pairs': {'margin': sum(prs.values()),
                                        'game_out': leave_out({g: [v] for g, v in prs.items()})['game_out']}}
        left, m = [], versions[n]
        for g, (labels, pairs, _removal) in data.items():
            for rule in sorted(set().union(*labels.values())):
                part = without_rule(labels, rule)
                ours, theirs = [{x for x in pairs[k] if x[0] in part and x[1] in part} for k in (fv.A, m)]
                left.append(sum(prs.values()) - prs[g] + pair_margin(ours - theirs, theirs - ours, part))
        res['versions'][n]['pairs']['rule_out'] = [min(left), max(left)]
    for share in SHARES:
        runs = [margins(k, share) for k in range(a.draws)]
        for n in versions:
            v = res['versions'][n]
            v['removal']['noise %g' % share] = summary(v['removal']['margin'], [total(r[n][0]) for r in runs])
            v['pairs']['noise %g' % share] = summary(v['pairs']['margin'], [sum(r[n][1].values()) for r in runs])
    for n in versions:
        for part in res['versions'][n].values():
            part['does_not_depend_on_the_sheets'] = holds(part)
    with open(a.result, 'w') as handle:
        json.dump(res, handle, indent=1, sort_keys=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
