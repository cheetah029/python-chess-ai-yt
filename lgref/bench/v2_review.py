"""Blind per-pair ratings for V2 (#423): a SUBJECTIVE metric (kind b).

The protocol is S3's (`pairwise_review`, the per-pair one): for each
game, two groupings shown as A and B, the side drawn per pair from a
seeded generator, method names hidden (the folder name is a hash),
groups the two share listed once; ONE FRESH REVIEWER per pair, which sees
only its packet, answers in JSON (`review.json`); the key
(`key.json`) says which side is which. Identical groupings are not
shown and are counted apart, never as ties.

Two studies use it (`docs/paper-a/lgref-v2-declaration.md`):

  c9      V2's rule level under split rule (a) against (b), on the
          development games where they differ. It FIXES C9 (the only
          rating that fixes anything), so it is made before the freeze.
  v2_v1   frozen V2's rule level against V1's grouping, on the
          development set and on the test set. Made after the freeze.
  v21_v2  V2.1's rule level against V2.0's, and
  v21_v1  V2.1's against V1's, both sets, after V2.1's freeze (#453).

V2's shared members (C10) are listed apart in its side of a packet, as
"shared, listed apart", not as group members. The reviewers are Claude
agents, the same model family as the method's author.

    python -m lgref.bench.v2_review c9 GAME...          # write packets
    python -m lgref.bench.v2_review v2_v1 GAME...
    python -m lgref.bench.v2_review v21_v2 GAME...   # and v21_v1
    python -m lgref.bench.v2_review --tally c9|v2_v1 GAME...
"""

import hashlib
import json
import os
import random
import sys

from lgref.bench import annotation, catalog
from lgref.bench.pairwise_review import PROMPT, parse

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
REVIEW_DIR = os.path.join(REPO, 'docs', 'paper-a', 'review-v2')

#: study -> (first method label, second method label)
STUDIES = {'c9': ('split_a', 'split_b'), 'v2_v1': ('lgref_v2', 'lgref'),
           # V2.1 (#453, lgref-v21-declaration.md), rated after its freeze
           'v21_v2': ('lgref_v21', 'lgref_v2'),
           'v21_v1': ('lgref_v21', 'lgref'),
           # the V2.1 retry's design candidates, development games only
           'r21a_v1': ('lgref_v21_ra', 'lgref'),
           'r21a_v2': ('lgref_v21_ra', 'lgref_v2'),
           # the frozen retry against V2.0 and V1 on the TEST set
           'r21_v2': ('lgref_v21_ra', 'lgref_v2'),
           'r21_v1': ('lgref_v21_ra', 'lgref')}

#: Studies that are design signals, rated on development games only.
DEV_ONLY = ('c9', 'r21a_v1', 'r21a_v2')


def _side_seed(study, game, seed=0):
    digest = hashlib.sha256('v2|{}|{}|{}'.format(study, game, seed)
                            .encode()).hexdigest()
    return int(digest[:12], 16)


def canon(grouping):
    """(sorted group tuples of statement positions, ungrouped positions,
    shared-apart positions). Shared-apart statements are not counted as
    ungrouped."""
    index = {n: i for i, n in enumerate(grouping.node_ids)}
    groups = sorted(tuple(sorted(index[n] for n in g))
                    for g in grouping.groups)
    shared = sorted(index[n] for n in
                    (grouping.info.get('shared_apart') or {}))
    grouped = {i for g in groups for i in g}
    free = sorted(index[n] for n in grouping.unclustered()
                  if index[n] not in shared and index[n] not in grouped)
    return groups, free, shared


def identical(a, b):
    return a[0] == b[0] and a[1] == b[1] and a[2] == b[2]


def section(first, second, first_is_a):
    """One comparison's text, laid out as `pairwise_review.pair_section`,
    plus each side's shared-apart statements."""
    a, b = (first, second) if first_is_a else (second, first)
    common = [g for g in a[0] if g in set(b[0])]
    lines = ['## Comparison P1', '',
             'A has {} groups, B has {}.'.format(len(a[0]), len(b[0])), '',
             'COMMON to A and B:']
    for number, g in enumerate(common, 1):
        lines.append('- C{}: statements {}'.format(
            number, ', '.join(map(str, g))))
    if not common:
        lines.append('- none')
    for side, (groups, free, shared) in (('A', a), ('B', b)):
        only = [g for g in groups if g not in set(common)]
        lines += ['', 'Only in {}:'.format(side)]
        for number, g in enumerate(only, 1):
            lines.append('- {}{}: statements {}'.format(
                side, number, ', '.join(map(str, g))))
        if not only:
            lines.append('- none')
        if free:
            lines.append('- ungrouped in {}: statements {}'.format(
                side, ', '.join(map(str, free))))
        if shared:
            lines.append('- in {}, listed apart as shared by several '
                         'groups (each also in at most one group above): '
                         'statements {}'.format(side,
                                                ', '.join(map(str, shared))))
    lines.append('')
    return '\n'.join(lines)


def build(study, game, first, second, seed=0):
    """(packet text or None if identical, key)."""
    names = STUDIES[study]
    ca, cb = canon(first), canon(second)
    if identical(ca, cb):
        return None, {'study': study, 'game': game, 'identical': True,
                      'methods': list(names)}
    first_is_a = random.Random(  # nosec B311: blinding only
        _side_seed(study, game, seed)).random() < 0.5
    lines = [PROMPT, '', '## The game', '', annotation.RULES[game], '',
             '## The statements', '', '```']
    for index, text in annotation.statements(game):
        lines.append('{:>3}  {}'.format(index, text))
    lines += ['```', '', section(ca, cb, first_is_a)]
    return '\n'.join(lines), {
        'study': study, 'game': game, 'identical': False,
        'methods': list(names),
        'A': names[0] if first_is_a else names[1],
        'B': names[1] if first_is_a else names[0]}


def folder(study, game, seed=0, review_dir=None):
    """Opaque: the reviewer reads the path, so it names no method."""
    digest = hashlib.sha256('v2pair|{}|{}|{}'.format(study, game, seed)
                            .encode()).hexdigest()[:10]
    return os.path.join(review_dir or REVIEW_DIR, study, game,
                        'pair-' + digest)


def groupings(study, game, seed=0):
    """The two groupings a study compares. Every study here rates a
    version frozen before #575 changed five games and #579 four more, so
    the games are read as they were then
    (`catalog.as_of(*catalog.ALL_STAGES)`)."""
    with catalog.as_of(*catalog.ALL_STAGES):
        return _groupings(study, game, seed)


def _groupings(study, game, seed=0):
    from lgref.bench import methods
    from lgref.identify.clauses import load

    nodes = load(catalog.game_path(game))
    if study in DEV_ONLY and catalog.game(game).split != 'dev':
        raise ValueError('{} is rated on development games only'
                         .format(study))
    if study.startswith('r21'):
        first, second = STUDIES[study]
        return (methods.run(first, nodes, seed=seed),
                methods.run(second, nodes, seed=seed))
    if study == 'c9':
        return (methods.lgref_v2(nodes, seed=seed, split_rule='components'),
                methods.lgref_v2(nodes, seed=seed, split_rule='largest'))
    if study == 'v21_v2':
        return (methods.lgref_v21(nodes, seed=seed),
                methods.lgref_v2(nodes, seed=seed))
    if study == 'v21_v1':
        return (methods.lgref_v21(nodes, seed=seed),
                methods.lgref(nodes, seed=seed))
    return methods.lgref_v2(nodes, seed=seed), methods.lgref(nodes, seed=seed)


def write(study, game, seed=0, review_dir=None):
    first, second = groupings(study, game, seed)
    text, key = build(study, game, first, second, seed)
    where = folder(study, game, seed, review_dir)
    os.makedirs(where, exist_ok=True)
    with open(os.path.join(where, 'key.json'), 'w') as handle:
        json.dump(key, handle, indent=1, sort_keys=True)
    if text is not None:
        with open(os.path.join(where, 'packet.md'), 'w') as handle:
            handle.write(text + '\n')
    return where, text is not None


def outcome(study, game, seed=0, review_dir=None):
    """The method rated better, 'tie', or 'identical'."""
    where = folder(study, game, seed, review_dir)
    with open(os.path.join(where, 'key.json')) as handle:
        key = json.load(handle)
    if key['identical']:
        return 'identical'
    with open(os.path.join(where, 'review.json')) as handle:
        verdict = parse(handle.read())['P1']['verdict'].strip().upper()
    if verdict == 'TIE':
        return 'tie'
    if verdict in ('A', 'B'):
        return key[verdict]
    raise ValueError('verdict {!r}'.format(verdict))


def tally(study, games, review_dir=None):
    """{game: outcome} and the counts (first better, tie, second better,
    identical)."""
    first, second = STUDIES[study]
    cells = {g: outcome(study, g, review_dir=review_dir) for g in games}
    counts = tuple(sum(1 for v in cells.values() if v == k)
                   for k in (first, 'tie', second, 'identical'))
    return cells, counts


def main(argv=None):
    argv = list(argv if argv is not None else sys.argv[1:])
    if argv and argv[0] == '--tally':
        cells, counts = tally(argv[1], argv[2:])
        print(json.dumps({'cells': cells, 'counts': counts}, indent=1))
        return
    study, games = argv[0], argv[1:]
    for game in games:
        where, shown = write(study, game)
        print(where, 'packet' if shown else 'identical')


if __name__ == '__main__':
    main()
