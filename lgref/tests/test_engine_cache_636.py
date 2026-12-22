"""#636: the engine's compiled-program cache is bounded, and bounding it
changes no answer.

ggp.game._PROGRAMS used to keep every description a process opened, each
with up to 256 models, so runs over many candidate texts grew to GBs.
It now keeps the _PROGRAM_CACHE most recently used programs."""

import json
import pickle

import pytest

import ggp.game as gg
from lgref.bench import catalog, probes
from lgref.bench import v22_display as vd


def text_n(n):
    """A tiny one-role game, a different description for each n."""
    return ('role(p)\ninit(c(0))\nlegal(p,a) :- true(c(0))\n'
            'next(c(1)) :- does(p,a)\nterminal :- true(c(1))\n'
            'goal(p,{}) :- true(c(1))\n'.format(n % 100))


@pytest.fixture(autouse=True)
def fresh_cache():
    gg._PROGRAMS.clear()
    yield
    gg._PROGRAMS.clear()


def test_the_cache_stays_bounded_over_many_texts():
    for n in range(60):
        game = gg.GGPGame(text_n(n))
        assert game.reasoner == 'fast'
        assert game.legal_moves('p') == ['a']
        assert len(gg._PROGRAMS) <= gg._PROGRAM_CACHE
    assert len(gg._PROGRAMS) == gg._PROGRAM_CACHE


def test_the_most_recently_used_programs_stay():
    first = gg.GGPGame(text_n(0))._program
    for n in range(1, gg._PROGRAM_CACHE + 5):
        gg.GGPGame(text_n(0))            # keeps 0 the most recent
        gg.GGPGame(text_n(n))
    assert gg.GGPGame(text_n(0))._program is first


def test_an_evicted_program_still_answers_and_copies_recompile():
    game = gg.GGPGame(text_n(7))
    for n in range(100, 100 + 2 * gg._PROGRAM_CACHE):
        gg.GGPGame(text_n(n))
    assert game._program_key not in gg._PROGRAMS
    assert game.legal_moves('p') == ['a']           # its own program
    copy = pickle.loads(pickle.dumps(game))          # re-attaches
    assert copy._program is not game._program
    assert copy.legal_moves('p') == game.legal_moves('p')
    copy.step({'p': 'a'})
    assert copy.is_terminal() and copy.goal('p') == 7


def _rows(game, cache_size, monkeypatch):
    monkeypatch.setattr(gg, '_PROGRAM_CACHE', cache_size)
    gg._PROGRAMS.clear()
    base = open(catalog.game_path(game)).read()
    states, _how = vd.full_state_set(game, base)
    refs = vd._Refs(game, base, states)
    texts = [base] + [probes.variant_text(base, c)
                      for c in probes.load_full_variants(game)[1]]
    out = []
    for k, text in enumerate(texts):
        job = (game, 'm', 'ownership', k, text, {1}, False, 0, 0, None)
        out.append(json.dumps(vd.evaluate(refs, job), sort_keys=True,
                              default=list))
        assert len(gg._PROGRAMS) <= cache_size
    return out


@pytest.mark.parametrize('game', ['nim', 'tictactoe'])
def test_removal_rows_are_the_same_with_a_cache_of_one(game, monkeypatch):
    """The removal check's rows of the base and every full reference
    taken as removals: a cache of 1 (every text recompiled again and
    again) gives the same bytes as a cache that never evicts."""
    assert _rows(game, 1, monkeypatch) == _rows(game, 10 ** 6, monkeypatch)
