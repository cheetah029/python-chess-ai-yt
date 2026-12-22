"""final-run-results.md's claims against V0-V2.1 match its verdict tables
(#624: the doc said "no game is strictly better" while montyhall is,
against V2.1, under both the D(b) and the touching scoring)."""
import os

RUNS = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                    'paper-a', 'runs')
DOC = os.path.join(RUNS, '..', 'final-run-results.md')
OLD = ('V0', 'V1', 'V2.0', 'V2.1')


def better_cells(path):
    """(game, version) cells reading 'better' in the first verdict table,
    for the versions V0-V2.1."""
    with open(path) as handle:
        lines = handle.read().split('\n')
    start = next(i for i, l in enumerate(lines) if l.startswith('## Verdict'))
    header = [c.strip() for c in lines[start + 2].strip('|').split('|')]
    cells = set()
    for line in lines[start + 4:]:
        if not line.startswith('|'):
            break
        row = [c.strip() for c in line.strip('|').split('|')]
        for name, value in zip(header[1:], row[1:]):
            if name in OLD and value == 'better':
                cells.add((row[0], name))
    return cells


def test_better_cells_on_a_hand_built_table(tmp_path):
    path = tmp_path / 't.md'
    path.write_text('## Verdict per game\n\n| game | V0 | V2.1 | V2.2 |\n'
                    '|---|---|---|---|\n| a | better | LOSES (x) | better |\n'
                    '| b | equal | better | LOSES |\n\nafter\n')
    assert better_cells(str(path)) == {('a', 'V0'), ('b', 'V2.1')}


def test_only_montyhall_against_v21_in_both_scorings():
    for name in ('final', 'final_12j'):
        path = os.path.join(RUNS, name, 'final_tables.md')
        assert better_cells(path) == {('montyhall', 'V2.1')}, name


def test_the_doc_states_it():
    with open(DOC) as handle:
        text = handle.read()
    assert 'strictly better only on montyhall\n  against V2.1' in text
    assert 'strictly better than V2.1 on montyhall only' in text
    assert 'no game is strictly better under the strict rule' not in text


def test_the_pair_check_rescore_keeps_the_old_count_and_every_strict_verdict():
    # #632: the rescored 12j records keep the old count beside the corrected one, and only V0's and V1's
    # pair counts and one net-pairs variation (tictactoe against V1) change.
    import json
    import os
    runs = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'paper-a', 'runs')
    old = json.load(open(os.path.join(runs, 'final_12j', 'final_scores.json')))
    new = json.load(open(os.path.join(runs, 'final_12j_pairs632', 'final_scores.json')))
    games = [g for g in old if isinstance(old[g], dict) and 'verdict' in old[g]]
    assert len(games) == 18 and set(games) <= set(new)
    flips = set()
    for g in games:
        assert new[g]['pairs_last_group'] == old[g]['pairs'], g
        for n in old[g]['verdict']:
            assert new[g]['verdict'][n]['verdict'] == old[g]['verdict'][n]['verdict'], (g, n)
            if new[g]['verdict'][n]['net_pairs_verdict'] != old[g]['verdict'][n]['net_pairs_verdict']:
                flips.add((g, n))
            if n not in ('V0', 'V1'):
                assert new[g]['pairs'][n] == old[g]['pairs'][n], (g, n)
    assert flips == {('tictactoe', 'V1')}
