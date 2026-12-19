"""#613 follow-up (scoring only, from the final run's records):

1. D(b)'s per-rule verdicts split by whether each side's closest valid removal touches the rule
   (both / only V2.3 / only the other / neither), for plain, coverage-corrected and K1.
2. Candidate measures, each scored on the same records:
   - 'touching': per rule, the closest valid removal among those that touch the rule; none = no match;
     a match beats no match, two matches compare by exactness;
   - 'touching_cov': the same candidates, compared by coverage of the rule first, then exactness;
   - 'jaccard': per rule, the best structural overlap |R & T| / |R | T| between the rule's statements R and a
     valid removal's touched statements T (higher wins; 0 = no match);
   - 'edit_jaccard': per rule, the best stored `edit_jaccard` (the reference's own edit overlap) of a valid removal;
   - 'normalised': exactness / the rule's own changed-atom count -- per rule this orders exactly as exactness, so it
     cannot change any W/T/L (listed for completeness).

usage (from the score tree): touching.py OUT_DIR > table"""

import collections
import json
import sys

sys.path[:0] = ['.', 'src', 'tools/final']


def _valid(row):
    return row['valid'] and not row['empty'] and row['changes']


def rule_rows(rows, method, setup_changes):
    """{rule: [(row, ablation, cid)]} of a method's valid removals (ownership procedure)."""
    out = collections.defaultdict(list)
    for row in rows:
        if row['method'] != method or row['procedure'] != 'ownership' or not _valid(row):
            continue
        for cid, agree in (row['changes_by_ref'] or {}).items():
            ab = (agree or {}).get('ablation')
            if ab is not None:
                out[setup_changes[cid]['rule']].append((row, ab, agree))
    return out


def touches(row, statements):
    return bool(set(row.get('touched') or ()) & statements)


# ---- per-rule values; None means "no match" ----------------------------------

def v_closest(cands, statements):
    """D(b)'s closest valid removal: (exactness, collateral), and whether it touches the rule."""
    if not cands:
        return None, None
    row, ab, _ = min(cands, key=lambda c: (c[1]['exactness'], c[1]['collateral'], c[0]['group']))
    return ab['exactness'], touches(row, statements)


def v_touching(cands, statements):
    t = [c for c in cands if touches(c[0], statements)]
    if not t:
        return None
    return min(c[1]['exactness'] for c in t)


def v_touching_cov(cands, statements):
    t = [c for c in cands if touches(c[0], statements)]
    if not t:
        return None
    return min((-len(set(c[0]['touched']) & statements) / float(len(statements)), c[1]['exactness']) for c in t)


def v_jaccard(cands, statements):
    best = 0.0
    for row, _ab, _ in cands:
        t = set(row.get('touched') or ())
        if t | statements:
            best = max(best, len(t & statements) / float(len(t | statements)))
    return None if best == 0 else -best          # smaller is better, like exactness


def v_edit_jaccard(cands, statements):
    vals = [a.get('edit_jaccard') for _r, _ab, a in cands if a.get('edit_jaccard') is not None]
    best = max(vals) if vals else 0.0
    return None if not best else -best


def compare(a, b):
    """+1 if a better, -1 if worse, 0 tie; None (no match) loses to any value, two Nones tie."""
    if a is None and b is None:
        return 0
    if a is None:
        return -1
    if b is None:
        return 1
    return (a < b) - (a > b)


MEASURES = {'touching': v_touching, 'touching_cov': v_touching_cov, 'jaccard': v_jaccard,
            'edit_jaccard': v_edit_jaccard}


def score_pair(rows, a, b, setup_changes, rules):
    """Per rule: D(b) plain outcome, its touching bucket, the coverage outcome, and each measure's outcome."""
    from lgref.bench import v22_display as vd
    ra, rb = rule_rows(rows, a, setup_changes), rule_rows(rows, b, setup_changes)
    res = []
    for rule in sorted({c['rule'] for c in setup_changes.values()}):
        st = rules.get(rule, set())
        ea, ta = v_closest(ra.get(rule, []), st)
        eb, tb = v_closest(rb.get(rule, []), st)
        entry = {'rule': rule}
        if ea is not None and eb is not None:              # D(b) counts only rules both can remove
            entry['plain'] = vd.outcome(ea, eb)
            entry['bucket'] = ('both' if ta and tb else 'only V2.3' if ta else 'only other' if tb else 'neither')
            ca = min(ra[rule], key=lambda c: (c[1]['exactness'], c[1]['collateral'], c[0]['group']))
            cb = min(rb[rule], key=lambda c: (c[1]['exactness'], c[1]['collateral'], c[0]['group']))
            xa = len(set(ca[0]['touched'] or ()) & st) / float(len(st)) if st else 0
            xb = len(set(cb[0]['touched'] or ()) & st) / float(len(st)) if st else 0
            entry['coverage'] = (1 if xa > xb else -1) if xa != xb else vd.outcome(ea, eb)
        for name, f in MEASURES.items():
            va, vb = f(ra.get(rule, []), st), f(rb.get(rule, []), st)
            entry[name] = compare(va, vb)
            entry[name + '_nomatch_both'] = va is None and vb is None
        res.append(entry)
    return res


def main():
    import score_final as sf
    from lgref.bench import annotation
    out = sys.argv[1]
    A = sf.A
    agg = collections.defaultdict(lambda: [0, 0, 0])
    nomatch = collections.Counter()
    for game in sf.GAMES:
        rules = collections.defaultdict(set)
        for i, names in annotation.reference(game).membership().items():
            for n in names:
                rules[n].add(i)
        rec = sf.display_record(out, game)
        egc = json.load(open('%s/egc_%s.json' % (out, game)))
        changes = rec['setup'][game]['changes']
        for name, m in sf.VERSIONS.items():
            for check, rows, a, b in (('plain', rec['rows'], A, m),
                                      ('K1', egc['rows'], '%s|%s' % (A, m), '%s|%s' % (m, A))):
                for e in score_pair(rows, a, b, changes, rules):
                    for scope in ('all', game if game == 'homestead' else None):
                        if scope is None:
                            continue
                        if 'plain' in e:
                            agg[(scope, check, name, 'D(b)', e['bucket'])][1 - e['plain']] += 1
                            agg[(scope, check, name, 'D(b) coverage', e['bucket'])][1 - e['coverage']] += 1
                        for meas in MEASURES:
                            agg[(scope, check, name, meas, '-')][1 - e[meas]] += 1
                            nomatch[(scope, check, name, meas)] += e[meas + '_nomatch_both']
    json.dump({'|'.join(k): v for k, v in agg.items()}, open(sys.argv[2], 'w'), indent=1) if len(sys.argv) > 2 else None
    for scope in ('all', 'homestead'):
        for check in ('plain', 'K1'):
            print('\n### %s, %s: D(b) per-rule verdicts by whether each closest removal touches the rule (W/T/L of V2.3)\n'
                  % ('18 games' if scope == 'all' else 'homestead', check))
            print('| against | both touch | only V2.3 touches | only the other touches | neither touches |')
            print('|---|---|---|---|---|')
            for kind in ('D(b)', 'D(b) coverage'):
                for name in sf.VERSIONS:
                    print('| %s%s | %s |' % (name, '' if kind == 'D(b)' else ' (coverage-corrected)', ' | '.join(
                        '%d/%d/%d' % tuple(agg[(scope, check, name, kind, b)])
                        for b in ('both', 'only V2.3', 'only other', 'neither'))))
            print('\n### %s, %s: candidate measures (W/T/L of V2.3; rules with no match on either side)\n'
                  % ('18 games' if scope == 'all' else 'homestead', check))
            print('| against | ' + ' | '.join(MEASURES) + ' |')
            print('|---|' + '---|' * len(MEASURES))
            for name in sf.VERSIONS:
                print('| %s | %s |' % (name, ' | '.join(
                    '%d/%d/%d (none %d)' % (tuple(agg[(scope, check, name, meas, '-')]) + (nomatch[(scope, check, name, meas)],))
                    for meas in MEASURES)))


if __name__ == '__main__':
    main()
