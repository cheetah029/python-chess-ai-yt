"""The 10-minute human check of Paper A (the user's decision,
2026-12-05): a fixed, seeded set of items, written before anyone
answers, so that nothing can be chosen after the answers are seen.

    python -m lgref.bench.human_check > docs/paper-a/human-check/items.json

Two parts, the same for every annotator (the user and their mentor):

- **Part A, 20 yes/no items (about 6 minutes).** "In this game, does
  statement S belong to the rule R?" R is the rule Claude's provisional
  reference sheet gives S (14 items, a TRUE assignment), or a rule of the
  same game that the sheet does NOT give S (6 items, a FOIL), so that
  answering "yes" to everything is visibly wrong. Every item shows the
  game's rules in plain words, the statement and the rule's name with a
  one-line description.
- **Part B, 6 ratings (about 4 minutes).** "Does this group make sense
  as ONE rule of the game?" on a 1-5 scale, for whole groups that a
  method displays: one group of V1 (V1.8) and one of V2 (V2.1) per
  game, the largest group of two or more statements that is not the
  setup group, shown without the method's name in a seeded order.

The games are small (tic-tac-toe, Nim, 3x3 Chomp: 22-35 statements) so
that a reader can hold each one in mind. Items are drawn with seed 0
from statements the sheet assigns to a rule (language, setup and
`init` statements are not asked about), with at least one shared statement
when the game has one.
"""

import json
import random
import sys

from lgref.bench import annotation

GAMES = ('tictactoe', 'nim', 'chomp_3x3')
TRUE_PER_GAME = (5, 5, 4)          # 14 true assignments
FOILS_PER_GAME = (2, 2, 2)         # 6 foils
SEED = 0
EXCLUDED = frozenset(['setup'])
METHODS = (('lgref', 'V1 (V1.8)'), ('lgref_v21_ra', 'V2 (V2.1)'))


def _rules_of(membership):
    names = set()
    for rules in membership.values():
        names |= set(rules)
    return sorted(names)


def part_a(seed=SEED):
    rng = random.Random(seed)  # nosec B311: a seeded sample, not security
    items = []
    for game, n_true, n_foil in zip(GAMES, TRUE_PER_GAME, FOILS_PER_GAME):
        sheet = annotation.reference(game)
        member = sheet.membership()
        text = dict(annotation.statements(game))
        # Rules a reader would name: not the setup group, and not the
        # initial position (a convention, not a reader's judgement).
        assigned = sorted(i for i, r in member.items()
                          if r - EXCLUDED and not text[i].startswith('init('))
        rules = [r for r in _rules_of(member) if r not in EXCLUDED]
        shared = [i for i in assigned if len(member[i]) > 1]
        picked = []
        if shared:
            picked.append(rng.choice(shared))
        rest = [i for i in assigned if i not in picked]
        picked += rng.sample(rest, n_true - len(picked))
        for index in picked:
            rule = rng.choice(sorted(member[index] - EXCLUDED))
            items.append({'game': game, 'statement': index,
                          'text': text[index], 'rule': rule,
                          'sheet_says': True})
        pool = [i for i in assigned if i not in picked]
        for index in rng.sample(pool, n_foil):
            others = [r for r in rules if r not in member[index]]
            items.append({'game': game, 'statement': index,
                          'text': text[index], 'rule': rng.choice(others),
                          'sheet_says': False})
    rng.shuffle(items)
    for number, item in enumerate(items, start=1):
        item['item'] = 'A{:02d}'.format(number)
    return items


def part_b(seed=SEED):
    from lgref.bench.experiments import _nodes, grouping_for
    rng = random.Random(seed + 1)  # nosec B311: a seeded order
    items = []
    for game in GAMES:
        nodes = _nodes(game)
        position = {n.node_id: i for i, n in enumerate(nodes)}
        text = dict(annotation.statements(game))
        setup = {n.node_id for n in nodes if n.head_kind == 'fluent_init'}
        for method, label in METHODS:
            grouping = grouping_for(method, nodes, 0)
            groups = [sorted(position[s] for s in g) for g in grouping.groups
                      if len(g) > 1 and set(g) != setup]
            groups.sort(key=lambda g: (-len(g), g))
            group = groups[0]
            items.append({'game': game, 'method': method, 'label': label,
                          'statements': group,
                          'texts': [text[i] for i in group]})
    rng.shuffle(items)
    for number, item in enumerate(items, start=1):
        item['item'] = 'B{:02d}'.format(number)
    return items


def build():
    return {
        'what': 'Paper A 10-minute human check (fixed before any answer)',
        'seed': SEED,
        'games': {g: annotation.RULES[g] for g in GAMES},
        'rule_names': {g: [r for r in _rules_of(
            annotation.reference(g).membership()) if r not in EXCLUDED]
            for g in GAMES},
        'part_a': {'question': 'In this game, does the statement belong '
                               'to this rule? (yes / no / unsure)',
                   'items': part_a()},
        'part_b': {'question': 'Does this group make sense as ONE rule '
                               'of the game? 1 = no, mixes unrelated '
                               'rules or is a meaningless fragment; '
                               '5 = yes, exactly one rule',
                   'items': part_b()},
        'hidden_from_annotators': ['sheet_says', 'method', 'label'],
    }


def main():
    json.dump(build(), sys.stdout, indent=1, sort_keys=True)
    sys.stdout.write('\n')


if __name__ == '__main__':
    main()
