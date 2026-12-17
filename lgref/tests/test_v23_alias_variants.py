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


def test_no_candidate_passes_once_homestead_is_scored():
    """With homestead's removal check (2026-12-13), every candidate loses
    it to V2.2 (1 / 41 / 3: homestead's groups change the same way under
    all of them, by amendment 1), so none passes; C3's only reason is
    homestead."""
    per = av._consistency()
    structure = av._read('v23_alias_structure_dev.json')
    verdict = av.verdicts(per, structure, av.removal(structure))
    assert not any(ok for ok, _r, _b in verdict.values())
    assert verdict['lgref_v23_c3'][1] == [
        'homestead: removal check vs V2.2 1/41/3']
    assert verdict['lgref_v23_c3'][2] > 0      # clearly better elsewhere
    # amendment 9 (F1 + F2): only fish and loan remain, 0 / 43 / 2
    assert verdict['lgref_v23_c3f'][1] == [
        'homestead: removal check vs V2.2 0/43/2']


def test_coverage_correction_on_homestead():
    """The declared coverage correction does not settle fish or loan for
    C3F (fish: both closest removals touch 1 of 3 fish statements; loan:
    C3F's closest valid removal for loan is not its loan group)."""
    record = av._read('v23_alias_removal_dev.json.gz')
    sub = dict(record, rows=[r for r in record['rows']
                             if r['game'] == 'homestead'])
    assert av.coverage_d(sub, 'lgref_v23_c3f', 'lgref_v22',
                         'homestead') == (0, 43, 2)


def test_homestead_v22_rows_reproduce_round_six():
    """V2.2's homestead removals in the new run reproduce its recorded
    round-6 result against V2.1 (41 / 3 / 1, results-v22.md)."""
    from lgref.bench import v22_display as vd
    rec = av._read('v23_c3_display_homestead_dev.json.gz')
    got = vd.d_b(rec, 'lgref_v22', 'lgref_v21_ra', 'ownership')
    assert (got['wins'], got['ties'], got['losses']) == (41, 3, 1)


def test_candidates_are_registered():
    for method, _l in av.CANDIDATES:
        assert method in methods.V2_METHODS
