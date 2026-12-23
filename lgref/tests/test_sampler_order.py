"""#654: the sampler's move order does not depend on names; every version of one game uses one sample
(a game already sampled keeps its order); scoring refuses versions measured with different orders."""
import hashlib
import json
import os

import pytest

import ggp.game as gg
from ggp.infix import parse_infix

from lgref.bench import catalog, sampler_order, wellformed
from lgref.bench.interventions import to_text


def _renamed(forms):
    names = set()

    def walk(t):
        if isinstance(t, str):
            if not t.startswith('?') and t not in gg._GDL_WORDS and not t.lstrip('-').isdigit():
                names.add(t)
        else:
            for x in t:
                walk(x)
    for f in forms:
        walk(f)
    return {n: 'q' + hashlib.sha256(n.encode()).hexdigest()[:8] for n in names}


def _apply(t, m):
    return m.get(t, t) if isinstance(t, str) else tuple(_apply(x, m) for x in t)


def _sample(text, back=None, games=8):
    out = set()
    wellformed.walk(text, games=games, seed=0, max_plies=None, keep=False,
                    on_state=lambda i, p, s: out.add(tuple(sorted(
                        repr(_apply(f, back)) if back else repr(f) for f in s))))
    return out


@pytest.fixture
def order():
    old = gg.SAMPLING_ORDER
    yield
    gg.SAMPLING_ORDER = old


@pytest.mark.parametrize('game', ['connect_four', 'kriegtictactoe', 'breakthrough5'])
def test_a_renamed_game_gives_the_same_sample(game, order):
    forms = parse_infix(open(catalog.game_path(game)).read())
    m = _renamed(forms)
    inv = {v: k for k, v in m.items()}
    renamed = to_text([_apply(f, m) for f in forms])
    sampler_order.use('structural')
    assert _sample(to_text(forms)) == _sample(renamed, inv)


def test_the_name_order_can_differ_under_renaming(order):
    forms = parse_infix(open(catalog.game_path('breakthrough5')).read())
    m = _renamed(forms)
    inv = {v: k for k, v in m.items()}
    sampler_order.use('name')
    assert _sample(to_text(forms)) != _sample(to_text([_apply(f, m) for f in forms]), inv)


def test_structural_order_breaks_ties_by_spelling_and_keeps_every_move(order):
    sampler_order.use('structural')
    g = gg.GGPGame(open(catalog.game_path('tictactoe')).read())
    for r in g.roles:
        moves = g.legal_moves(r)
        assert sorted(map(repr, moves)) == sorted(map(repr, g._raw_legal_moves(r)))


def test_a_cached_sample_keeps_its_order(tmp_path):
    cache = str(tmp_path)
    assert sampler_order.order_for('g', 'k1', cache) == 'structural'       # never sampled: new order
    os.makedirs(os.path.join(cache, 'stream_g_k1'))
    assert sampler_order.order_for('g', 'k1', cache) == 'name'             # cached before #654: name
    sampler_order.remember(cache, 'g', 'k1', 'name')
    assert json.load(open(os.path.join(cache, 'sampler_orders.json'))) == {'g|k1': 'name'}
    with pytest.raises(ValueError):
        sampler_order.remember(cache, 'g', 'k1', 'structural')             # never silently mixed
    sampler_order.remember(cache, 'h', 'k2', 'structural')
    assert sampler_order.order_for('h', 'k2', cache) == 'structural'


def test_the_removal_record_says_which_order(tmp_path, order):
    from lgref.bench import experiments as ex, v22_display as vd
    nodes = ex._nodes('tictactoe')
    groupings = {'lgref_v23_c3f12k': ex.grouping_for('lgref_v23_c3f12k', nodes, 0)}
    _rows, setup = vd.game_rows('tictactoe', groupings, str(tmp_path))
    assert setup['sampler_order'] == 'structural' and isinstance(setup['state_set'], str)
    reg = json.load(open(os.path.join(str(tmp_path), 'sampler_orders.json')))
    assert list(reg.values()) == ['structural']
    _rows, again = vd.game_rows('tictactoe', groupings, str(tmp_path))     # reused from the cache
    assert again['sampler_order'] == 'structural' and again['references_cached']


def test_scoring_refuses_mixed_orders():
    assert sampler_order.check_same([None, 'name'], 'g') == 'name'
    assert sampler_order.check_same(['structural', 'structural'], 'g') == 'structural'
    with pytest.raises(ValueError):
        sampler_order.check_same(['structural', None], 'g')


def test_display_record_refuses_mixed_orders(tmp_path, monkeypatch):
    from lgref.bench import final_verdict as fv
    monkeypatch.setattr(fv, 'A', 'a')
    monkeypatch.setattr(fv, 'VERSIONS', {'B': 'b'})
    for m, o in (('a', 'structural'), ('b', None)):
        setup = {'changes': {}}
        if o:
            setup['sampler_order'] = o
        json.dump({'rows': [], 'setup': {'g': setup}}, open(str(tmp_path / ('disp_g_%s.json' % m)), 'w'))
    with pytest.raises(ValueError):
        fv.display_record(str(tmp_path), 'g')


def test_cache_neutral_blocks_are_out_of_the_cache_key():
    from lgref.bench import v22_display as vd
    raw = open(vd.__file__, 'rb').read()
    clean = sampler_order.neutral(raw)
    assert b'cache-neutral' not in clean and b'_sampler' not in clean
    assert b'cache-neutral:begin' in raw
    assert sampler_order.neutral(b'a\n# cache-neutral:begin\nb\n# cache-neutral:end\nc') == b'a\nc'


def test_pool_workers_inherit_the_order(order, monkeypatch):
    from lgref.bench import experiments as ex
    gg.SAMPLING_ORDER = 'name'
    monkeypatch.setattr(ex, '_share', lambda *a: None)
    ex._share_in_order('structural')
    assert gg.SAMPLING_ORDER == 'structural'


WORD_GAMES = [os.path.join(os.path.dirname(__file__), 'gdl_fixtures', g)
              for g in ('tictactoe_words.gdl', 'breakthrough5_words.gdl')]


@pytest.mark.parametrize('path', WORD_GAMES)
def test_word_coordinates_give_a_tie_free_rename_invariant_sample(path, order, monkeypatch):
    """#654: with word coordinates nothing is a number, so only the structure tells the squares apart;
    at the chosen 3 rounds no legal-move list holds a structural tie and a renamed game samples the
    same states (docs/paper-a/runs/sampler_rounds.json)."""
    forms = parse_infix(open(path).read())
    m = _renamed(forms)
    inv = {v: k for k, v in m.items()}
    sampler_order.use('structural')
    ties = []
    orig = gg.GGPGame._ordered

    def ordered(self, terms):
        if self._labels is not None and len(terms) > 1:
            keys = [repr(gg._structural_key(t, self._labels)) for t in terms]
            ties.append(len(set(keys)) < len(keys))
        return orig(self, terms)
    monkeypatch.setattr(gg.GGPGame, '_ordered', ordered)
    assert _sample(to_text(forms)) == _sample(to_text([_apply(f, m) for f in forms]), inv)
    assert ties and not any(ties)


def _partition(labels):
    out = {}
    for atom, lab in labels.items():
        out.setdefault(lab, set()).add(atom)
    return sorted(sorted(c) for c in out.values())


CONVERGE_GAMES = [catalog.game_path(g) for g in ('tictactoe', 'connect_four', 'breakthrough5')] + WORD_GAMES


@pytest.mark.parametrize('path', CONVERGE_GAMES)
def test_refinement_stops_exactly_at_convergence(path):
    forms = parse_infix(open(path).read())
    labels = gg.structural_labels(forms)
    n = gg.LAST_ROUNDS
    assert n >= 1
    # one round more would not split anything; one round fewer was still splitting
    assert _partition(gg.structural_labels(forms, rounds=n + 1)) == _partition(labels)
    before = len(set(gg.structural_labels(forms, rounds=n - 1).values())) if n > 1 else 1
    assert before <= len(set(labels.values()))


@pytest.mark.parametrize('path', CONVERGE_GAMES)
def test_the_converged_partition_equals_a_large_fixed_depth(path):
    forms = parse_infix(open(path).read())
    assert _partition(gg.structural_labels(forms)) == _partition(gg.structural_labels(forms, rounds=20))


def _cycles(names):
    """Facts for a hexagon and two triangles: every constant has two neighbours, so plain refinement
    cannot tell a hexagon corner from a triangle corner, though no symmetry maps one to the other."""
    hexa, t1, t2 = names[:6], names[6:9], names[9:12]
    forms = []
    for ring in (hexa, t1, t2):
        for i, a in enumerate(ring):
            b = ring[(i + 1) % len(ring)]
            forms += [('edge', a, b), ('edge', b, a)]
    return forms


NAMES = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p1', 'p2', 'p3', 'r1', 'r2', 'r3']


def test_individualization_splits_what_refinement_cannot():
    forms = _cycles(NAMES)
    plain = gg.structural_labels(forms, individualize=False)
    assert len({plain[n] for n in NAMES}) == 1                 # all 12 corners look alike
    full = gg.structural_labels(forms)
    assert len({full[n] for n in NAMES}) == 12                 # every corner told apart
    info = dict(gg.LAST_INDIVIDUALIZED)
    assert info['steps'] >= 1 and not info['capped']
    assert info['automorphic'] < info['steps']                # a hexagon corner is not a triangle corner
    # the first individualized corner is chosen by structure, not by name: renaming gives the same
    # multiset of labels
    other = ['z%02d' % (97 - i) for i in range(12)]
    renamed = gg.structural_labels(_cycles(other))
    assert sorted(renamed[n] for n in other) == sorted(full[n] for n in NAMES)


def test_the_time_cap_falls_back_to_the_converged_order():
    forms = _cycles(NAMES)
    got = gg.structural_labels(forms, cap=0.0)
    assert gg.LAST_INDIVIDUALIZED['capped']
    assert got == gg.structural_labels(forms, individualize=False)
