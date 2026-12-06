"""A probe can state and test a fact of no arguments (#505).

The engine holds a fact such as Kuhn poker's `dealing` as the 1-tuple
('dealing',). `probes._term` unwraps a bare word to the string, which is
right for moves (`noop`) but made such a fact impossible to put in a
probe state or test with `holds`: the probe silently described a
different state. No targeted probe used one, so no recorded result
changes.
"""

import lgref  # noqa: F401
from lgref.bench import catalog, probes, wellformed


def _game(name):
    with open(catalog.game_path(name)) as handle:
        return wellformed.open_game(handle.read())


def test_a_bare_fact_is_held_as_the_engine_holds_it():
    game = _game('kuhnpoker')
    assert probes._state('dealing') == set(game.state)


def test_a_probe_state_with_a_bare_fact_reaches_the_deal():
    game = _game('kuhnpoker')
    probe = {'state': 'dealing',
             'expect': [{'legal': 'random deal(k,q)'},
                        {'holds': 'dealing'}]}
    assert probes.run_probe(game, probe) == (True, 'ok')


def test_targeted_probes_have_no_bare_facts():
    for name in probes.games_with_variants():
        _meta, changes = probes.load_variants(name)
        for change in changes:
            for probe in change.probes:
                assert all(not isinstance(t, str)
                           for t in probes._terms(probe['state']))
