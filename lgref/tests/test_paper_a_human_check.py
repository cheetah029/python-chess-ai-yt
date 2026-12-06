"""The 10-minute human check (2026-12-05) is fixed before any answer:
the committed items are exactly what the seeded generator writes."""

import json
import os

from lgref.bench import annotation, human_check

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'human-check', 'items.json')


def test_items_are_the_generator_output():
    with open(DOC) as handle:
        assert json.load(handle) == json.loads(json.dumps(
            human_check.build(), sort_keys=True))


def test_part_a_has_14_true_items_and_6_foils_and_they_are_right():
    items = human_check.part_a()
    assert len(items) == 20
    assert sum(i['sheet_says'] for i in items) == 14
    for item in items:
        member = annotation.reference(item['game']).membership()
        assert (item['rule'] in member[item['statement']]) \
            == item['sheet_says']
        assert item['rule'] not in human_check.EXCLUDED
        assert not item['text'].startswith('init(')
    assert len({(i['game'], i['statement']) for i in items}) == 20


def test_part_b_one_group_per_method_per_game():
    items = human_check.part_b()
    assert sorted((i['game'], i['method']) for i in items) == sorted(
        (g, m) for g in human_check.GAMES for m, _l in human_check.METHODS)
    assert all(len(i['statements']) >= 2 for i in items)


def test_seeded():
    assert human_check.part_a() == human_check.part_a()
