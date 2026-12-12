"""The V2.3 alias candidates against V2.2 (#532): the document is the
generator's output, every candidate and V2.2 has every game, rewrite and
seed, and the verdicts are what the run files say."""

import os

from lgref.bench import methods
from lgref.bench import v23_alias_variants as av

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'results-v23-alias-variants.md')


def test_the_doc_is_what_the_generator_writes():
    with open(DOC) as handle:
        assert handle.read() == av.build(), (
            'regenerate: python -m lgref.bench.v23_alias_variants print > '
            'docs/paper-a/results-v23-alias-variants.md')


def test_every_method_game_rewrite_and_seed_is_present():
    per = av._consistency()
    for method in (av.BASE,) + tuple(m for m, _l in av.CANDIDATES):
        for game in av.GAMES:
            for _f, names in av.FAMILIES:
                for name in names:
                    assert len(per[(method, game, name)]) == 5, (
                        method, game, name)


def test_v22s_old_six_reproduce_its_recorded_consistency():
    per = av._consistency()
    frozen = [g for g in av.GAMES if g != 'homestead']
    old = av.FAMILIES[0][1]
    got = sum(av._mean([av._mean(per[(av.BASE, g, n)]) for g in frozen])
              for n in old) / len(old)
    assert round(got, 4) == 0.9672


def test_only_c3_passes_and_every_failure_has_its_reasons():
    """Amendment 8 (#532): c3 (r7a with ending-condition and shared-helper
    aliases kept) is the only candidate at least as good as V2.2
    everywhere measured; homestead's removal check is still held until
    the design is final, so this verdict is on the other games."""
    per = av._consistency()
    structure = av._read('v23_alias_structure_dev.json')
    verdict = av.verdicts(per, structure, av.removal(structure))
    assert {m: ok for m, (ok, _r, _b) in verdict.items()} == {
        m: m == 'lgref_v23_c3' for m, _l in av.CANDIDATES}
    assert all(reasons for ok, reasons, _b in verdict.values() if not ok)
    assert verdict['lgref_v23_c3'][2] > 0      # clearly better somewhere


def test_candidates_are_registered():
    for method, _l in av.CANDIDATES:
        assert method in methods.V2_METHODS
