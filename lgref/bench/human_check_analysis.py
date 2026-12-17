"""The analysis of the human check's answers, written before anyone
answered (#520). It applies the analysis declared in
`docs/paper-a/human-check/items.json` (`analysis`) and nothing else.

    python -m lgref.bench.human_check_analysis A.json [B.json ...] \\
        > docs/paper-a/results-human-check.md

Each answer file is what the answer page downloads:
{"items_fingerprint", "annotator": {"name", "role", "saved", "minutes"},
 "answers": [{"item", "answer", "comment"}]}. A file made for other items
(another fingerprint) is refused. "Not sure" is reported apart, never as
right or wrong; comments are listed, never scored.
"""

import json
import os
import statistics
import sys

ITEMS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                     'paper-a', 'human-check', 'items.json')
NOT_SURE = 'Not sure'
ATTENTION_FLOOR = 2 / 3.0
YES_NO = ('b', 'e', 'g', 'i')


def load_items(path=ITEMS):
    with open(path) as handle:
        items = json.load(handle)
    by_id = {}
    for part in items['parts'].values():
        for fmt, lst in part['items'].items():
            for it in lst:
                by_id[it['item']] = dict(it, format=fmt)
    return items, by_id


def load_answers(paths, items):
    out = []
    for path in paths:
        with open(path) as handle:
            got = json.load(handle)
        if got.get('items_fingerprint') != items['fingerprint']:
            raise ValueError('{} answers other items (fingerprint {}), not '
                             'these ({})'.format(
                                 path, got.get('items_fingerprint'),
                                 items['fingerprint']))
        who = got.get('annotator', {})
        label = who.get('name') or 'annotator {}'.format(len(out) + 1)
        out.append({'label': label, 'role': who.get('role', ''),
                    'minutes': who.get('minutes'),
                    'answers': {a['item']: a.get('answer', '')
                                for a in got['answers']},
                    'comments': {a['item']: a.get('comment', '')
                                 for a in got['answers']
                                 if a.get('comment')}})
    return out


def _of(by_id, fmt):
    return [it for it in by_id.values() if it['format'] == fmt]


def _share(hits, total):
    return '{} / {}'.format(hits, total) if total else 'n/a'


# ---- per-format scores ------------------------------------------------------

def attention(by_id, person):
    """Foils answered "no" (b, g, i) and intruders found (c)."""
    hit = total = 0
    for it in by_id.values():
        a = person['answers'].get(it['item'], '')
        if it['format'] in ('b', 'g', 'i') and it.get('foil'):
            total += 1
            hit += a == 'no'
        if it['format'] == 'c' and it.get('intruder'):
            total += 1
            hit += a == it['answer_key']
    return hit, total


def coherence(by_id, people):
    """{source: [ratings]} over every person; a group shown for several
    methods counts for each."""
    out = {}
    for it in _of(by_id, 'a'):
        for person in people:
            a = person['answers'].get(it['item'], '')
            if a in ('1', '2', '3', '4', '5'):
                for source in it['sources']:
                    out.setdefault(source, []).append(int(a))
    return out


def keyed(by_id, people, fmt, key=lambda it: it['answer_key']):
    """Per person: (right, wrong, not sure, blank) against the key."""
    out = {}
    for person in people:
        r = w = n = b = 0
        for it in _of(by_id, fmt):
            a = person['answers'].get(it['item'], '')
            if a == NOT_SURE:
                n += 1
            elif not a:
                b += 1
            elif a == key(it):
                r += 1
            else:
                w += 1
        out[person['label']] = (r, w, n, b)
    return out


def preference(by_id, people):
    """Per person and comparator: choices for the representative, and
    choices for side A (the side-order check)."""
    out = {}
    for person in people:
        rep = side_a = n = 0
        by_cmp = {}
        for it in _of(by_id, 'd'):
            a = person['answers'].get(it['item'], '')
            if a not in ('A', 'B'):
                continue
            rep_side = 'A' if it['side_order'] == 'representative_first' \
                else 'B'
            other = [m for m in it['sides'].values()
                     if m != it['sides'][rep_side]][0]
            won = a == rep_side
            got = by_cmp.setdefault(other, [0, 0])
            got[0] += won
            got[1] += 1
            rep += won
            side_a += a == 'A'
            n += 1
        out[person['label']] = (rep, side_a, n, by_cmp)
    return out


def split(by_id, people):
    out = {}
    for person in people:
        said = match = n = 0
        for it in _of(by_id, 'e'):
            a = person['answers'].get(it['item'], '')
            if a not in ('yes', 'no'):
                continue
            n += 1
            said += a == 'yes'
            match += (a == 'yes') == bool(it['sheet_says_split'])
        out[person['label']] = (said, match, n)
    return out


def membership_true(by_id, people, fmt):
    """Endorsement of the true (non-foil) memberships, per person."""
    out = {}
    for person in people:
        yes = n = 0
        for it in _of(by_id, fmt):
            if it.get('foil'):
                continue
            a = person['answers'].get(it['item'], '')
            if a in ('yes', 'no'):
                n += 1
                yes += a == 'yes'
        out[person['label']] = (yes, n)
    return out


# ---- agreement --------------------------------------------------------------

def _kappa(pairs, weights=None):
    """Cohen's kappa (linear weights over ordered categories if
    `weights` is the ordered category list). None if undefined."""
    if not pairs:
        return None
    cats = weights or sorted({x for p in pairs for x in p})
    k = len(cats)
    if k < 2:
        return None
    index = {c: i for i, c in enumerate(cats)}

    def w(a, b):
        if weights is None:
            return 0.0 if a == b else 1.0
        return abs(index[a] - index[b]) / float(k - 1)

    n = float(len(pairs))
    observed = sum(w(a, b) for a, b in pairs) / n
    pa = {c: sum(1 for a, _b in pairs if a == c) / n for c in cats}
    pb = {c: sum(1 for _a, b in pairs if b == c) / n for c in cats}
    expected = sum(pa[a] * pb[b] * w(a, b) for a in cats for b in cats)
    if expected == 0:
        return None
    return 1.0 - observed / expected


def agreement(by_id, people):
    """Raw agreement per format, kappa on the pooled yes/no formats and
    weighted kappa on the ratings, for the first two people."""
    if len(people) < 2:
        return None
    p, q = people[0]['answers'], people[1]['answers']
    rows = {}
    for fmt in 'abcdeghi':
        both = [(p.get(it['item'], ''), q.get(it['item'], ''))
                for it in _of(by_id, fmt)]
        both = [(a, b) for a, b in both if a and b]
        rows[fmt] = (sum(a == b for a, b in both), len(both))
    yes_no = [(p.get(it['item']), q.get(it['item']))
              for fmt in YES_NO for it in _of(by_id, fmt)]
    yes_no = [(a, b) for a, b in yes_no if a in ('yes', 'no')
              and b in ('yes', 'no')]
    ratings = [(p.get(it['item']), q.get(it['item']))
               for it in _of(by_id, 'a')]
    ratings = [(a, b) for a, b in ratings
               if a and b and a in '12345' and b in '12345']
    return rows, (_kappa(yes_no), len(yes_no)), (
        _kappa(ratings, ['1', '2', '3', '4', '5']), len(ratings))


# ---- the document ----------------------------------------------------------

LABELS = {'lgref': 'V1', 'lgref_v2': 'V2.0', 'lgref_v21_ra': 'V2.1',
          'lgref_v22': 'V2.2', 'random_matched_v22': 'random (V2.2 shapes)',
          'random_matched_v21_ra': 'random (V2.1 shapes)'}


def _fmt(x, digits=2):
    return 'n/a' if x is None else '{:.{d}f}'.format(x, d=digits)


def build(people, items, by_id):
    out = ['# Paper A: the human check, results', '',
           'Generated by `python -m lgref.bench.human_check_analysis` from '
           'the answer files; the analysis is the one declared in '
           '`docs/paper-a/human-check/items.json` before anyone answered '
           '(#507, #520). Items fingerprint `{}`.'.format(
               items['fingerprint'][:12]), '',
           '**What this can and cannot support** (declared):', '']
    out += ['- can: ' + c for c in items['analysis']['can_claim']]
    out += ['- cannot: ' + c for c in items['analysis']['cannot_claim']]
    out += ['', '## Who answered', '',
            '| person | role | minutes |', '|---|---|---|']
    out += ['| {} | {} | {} |'.format(p['label'], p['role'] or '-',
                                      p['minutes'] if p['minutes']
                                      is not None else '-') for p in people]
    out += ['', '## Attention check (foils answered "no", intruders found)',
            '', '| person | right | flagged (below 2/3) |', '|---|---|---|']
    for p in people:
        h, t = attention(by_id, p)
        out.append('| {} | {} | {} |'.format(
            p['label'], _share(h, t),
            'yes' if t and h / float(t) < ATTENTION_FLOOR else 'no'))
    out += ['', '## Coherence ratings (1-5) by source (descriptive)', '',
            '| source | ratings | mean | median |', '|---|---|---|---|']
    for source, vals in sorted(coherence(by_id, people).items()):
        out.append('| {} | {} | {} | {} |'.format(
            LABELS.get(source, source), len(vals),
            _fmt(statistics.mean(vals)), _fmt(statistics.median(vals), 1)))
    out += ['', '## Keyed formats: right / wrong / not sure / blank', '',
            '| person | b membership | c odd one out | g description '
            '| h position | i sheet membership |', '|---|---|---|---|---|---|']
    scores = {f: keyed(by_id, people, f) for f in 'bcghi'}
    for p in people:
        out.append('| {} | '.format(p['label']) + ' | '.join(
            '{} / {} / {} / {}'.format(*scores[f][p['label']])
            for f in 'bcghi') + ' |')
    out += ['', '## Endorsement of true memberships (yes / answered)', '',
            '| person | b (method groups) | i (reference sheets) |',
            '|---|---|---|']
    mb, mi = (membership_true(by_id, people, f) for f in ('b', 'i'))
    for p in people:
        out.append('| {} | {} | {} |'.format(
            p['label'], _share(*mb[p['label']]), _share(*mi[p['label']])))
    out += ['', '## Preference between two groupings of the same rule', '',
            '| person | chose V2\'s representative | per comparator | chose '
            'side A |', '|---|---|---|---|']
    prefs = preference(by_id, people)
    for p in people:
        rep, side_a, n, by_cmp = prefs[p['label']]
        per = ', '.join('vs {}: {}'.format(LABELS.get(m, m), _share(*v))
                        for m, v in sorted(by_cmp.items()))
        out.append('| {} | {} | {} | {} |'.format(
            p['label'], _share(rep, n), per or '-', _share(side_a, n)))
    out += ['', '## Split (should this group be split?)', '',
            '| person | answered "split" | matches the sheet |',
            '|---|---|---|']
    splits = split(by_id, people)
    for p in people:
        said, match, n = splits[p['label']]
        out.append('| {} | {} | {} |'.format(p['label'], _share(said, n),
                                             _share(match, n)))
    agreed = agreement(by_id, people)
    out += ['', '## Agreement between the two people', '']
    if agreed is None:
        out.append('Only one answer file: no agreement to report.')
    else:
        rows, (k_yn, n_yn), (k_r, n_r) = agreed
        out += ['| format | same answer |', '|---|---|']
        out += ['| {} | {} |'.format(f, _share(*rows[f]))
                for f in sorted(rows)]
        out += ['', 'Cohen\'s kappa, yes/no formats pooled (b, e, g, i): {} '
                'on {} items. Weighted kappa, ratings (a): {} on {} items. '
                'On so few items kappa has a wide interval.'.format(
                    _fmt(k_yn), n_yn, _fmt(k_r), n_r)]
    out += ['', '## Naming (f) and comments (read, never scored)', '']
    for p in people:
        for it in _of(by_id, 'f'):
            a = p['answers'].get(it['item'], '')
            if a:
                out.append('- {} named {}: "{}"'.format(
                    p['label'], it['item'], a))
        for item, text in sorted(p['comments'].items()):
            out.append('- {} on {}: "{}"'.format(p['label'], item, text))
    return '\n'.join(out) + '\n'


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    items, by_id = load_items()
    people = load_answers(argv, items)
    sys.stdout.write(build(people, items, by_id))


if __name__ == '__main__':
    main()
