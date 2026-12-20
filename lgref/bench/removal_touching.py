"""The removal check's main measure from 2026-12-19 (#615): "touching".

Per reference rule, only valid removals that touch at least one of the rule's statements count. A version
with such a removal (a match) beats a version without one; two matches compare by exactness (smaller is
better), as D(b) does. Rules with no match on either side are ties.

Variations reported beside it (chosen after dev results, before the freeze; protocol.md, Departures):
- `touching_cov`: the same candidates, compared by coverage of the rule's statements first, then exactness;
- `jaccard`: the best structural overlap |R & T| / |R | T| between the rule's statements R and a valid
  removal's touched statements T (higher is better; 0 = no match);
- `edit_jaccard`: the best stored `edit_jaccard` of a valid removal (the reference's own edit overlap);
- `db`: D(b) itself (the closest valid removal, touching the rule or not), for reference. As in
  `v22_display.d_b`, D(b) counts only rules where both versions have a valid removal.

Why (#613, docs/paper-a/issue-613-steps-0-2.md): under D(b), a rule's closest removal often touches none of
the rule; its value is then the rule's whole shortfall plus that removal's collateral, so the verdict reduces
to which version owns the least harmful group.

A record is `v22_display`'s: {'rows': [...], 'setup': {game: {'changes': {cid: {'rule': ...}}}}}."""

import collections


# Dated note appended to the older generated result documents whose
# removal-check margins are D(b) (#615). Their generators append it, so each
# document stays exactly what its generator writes.
DB_NOTE = (
    '\n\n## Note (2026-12-19, #615): margins quoted here are D(b) margins\n'
    '\n'
    'Since 2026-12-19 the removal check\'s main measure is "touching" '
    '(protocol.md, Departures).\n'
    'Every removal-check number in this document is D(b) and stays as '
    'written. Under D(b), many\n'
    'rules are decided by removals that touch none of the rule, by whichever '
    'version owns the least\n'
    'harmful group (#613). So a D(b) margin can overstate how well a grouping '
    'matches the rules. The\n'
    'V2.3 final run\'s tables under touching are in '
    '`final-run-results.md`, section 0.\n')

MEASURES = ('touching', 'touching_cov', 'jaccard', 'edit_jaccard')


def rule_statements(game):
    """{rule: set of statement indices} from the game's reference sheet."""
    from lgref.bench import annotation
    out = collections.defaultdict(set)
    for index, names in annotation.reference(game).membership().items():
        for name in names:
            out[name].add(index)
    return dict(out)


def _valid(row):
    return bool(row['valid']) and not row['empty'] and bool(row['changes'])


def candidates(record, method, game, procedure='ownership'):
    """{rule: [(row, ablation, agreement)]} of the method's valid removals on the game."""
    changes = record['setup'][game]['changes']
    out = collections.defaultdict(list)
    for row in record['rows']:
        if row['method'] != method or row['procedure'] != procedure or row.get('game', game) != game \
                or not _valid(row):
            continue
        for cid, agree in (row['changes_by_ref'] or {}).items():
            ab = (agree or {}).get('ablation')
            if ab is not None:
                out[changes[cid]['rule']].append((row, ab, agree))
    return out


def _touched(row):
    return set(row.get('touched') or ())


# ---- per-rule values: smaller is better; None = no match -------------------

def value(measure, cands, statements):
    if measure == 'db':
        if not cands:
            return None
        return min((c[1]['exactness'], c[1]['collateral'], c[0]['group']) for c in cands)[0]
    if measure in ('touching', 'touching_cov'):
        hit = [c for c in cands if _touched(c[0]) & statements]
        if not hit:
            return None
        if measure == 'touching':
            return min(c[1]['exactness'] for c in hit)
        return min((-len(_touched(c[0]) & statements) / float(len(statements)), c[1]['exactness'])
                   for c in hit)
    if measure == 'jaccard':
        best = 0.0
        for row, _ab, _a in cands:
            t = _touched(row)
            if t | statements:
                best = max(best, len(t & statements) / float(len(t | statements)))
        return None if best == 0 else -best
    if measure == 'edit_jaccard':
        vals = [a.get('edit_jaccard') for _r, _ab, a in cands if a.get('edit_jaccard')]
        return -max(vals) if vals else None
    raise ValueError(measure)


def compare(a, b):
    """+1 if a is better, -1 if worse, 0 a tie; no match loses to any match; two no-matches tie."""
    if a is None and b is None:
        return 0
    if a is None:
        return -1
    if b is None:
        return 1
    return (a < b) - (a > b)


def score(record, a, b, game, measure='touching', statements=None, procedure='ownership'):
    """Wins/ties/losses of method a against method b on one game, plus 'none' (rules with no match on either
    side) and the per-rule outcomes. For 'db', rules where either side has no valid removal are skipped, as
    in `v22_display.d_b`."""
    statements = rule_statements(game) if statements is None else statements
    ca, cb = candidates(record, a, game, procedure), candidates(record, b, game, procedure)
    rules = sorted({c['rule'] for c in record['setup'][game]['changes'].values()})
    out = {'wins': 0, 'ties': 0, 'losses': 0, 'none': 0, 'rules': {}}
    for rule in rules:
        st = statements.get(rule, set())
        va, vb = value(measure, ca.get(rule, []), st), value(measure, cb.get(rule, []), st)
        if measure == 'db' and (va is None or vb is None):
            continue
        o = compare(va, vb)
        out['rules'][rule] = o
        out['wins' if o == 1 else 'ties' if o == 0 else 'losses'] += 1
        out['none'] += va is None and vb is None
    return out
