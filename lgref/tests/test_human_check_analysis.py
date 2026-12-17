"""The human-check analysis (#520), tested on fake answers before any
real answer exists."""

import json

import pytest

from lgref.bench import human_check_analysis as hca


@pytest.fixture(scope='module')
def loaded():
    return hca.load_items()


def _key(it):
    """The right answer of a keyed item, else a plausible one."""
    fmt = it['format']
    if 'answer_key' in it:
        return it['answer_key']
    return {'a': '4', 'd': 'A', 'e': 'no', 'f': 'a rule'}[fmt]


def _file(tmp_path, name, items, answers, shown=None):
    path = tmp_path / (name + '.json')
    path.write_text(json.dumps({
        'items_fingerprint': items['fingerprint'],
        'annotator': {'name': name if shown is None else shown, 'role': '',
                      'minutes': 17},
        'answers': [{'item': i, 'answer': a, 'comment': ''}
                    for i, a in answers.items()]}))
    return str(path)


def test_a_perfect_reader_passes_every_check(loaded, tmp_path):
    items, by_id = loaded
    perfect = {i: _key(it) for i, it in by_id.items()}
    people = hca.load_answers([_file(tmp_path, 'P', items, perfect)], items)
    hit, total = hca.attention(by_id, people[0])
    assert total == 6 + 3 and hit == total          # 6 foils, 3 intruders
    for fmt in 'bcghi':
        right, wrong, unsure, blank = hca.keyed(by_id, people, fmt)['P']
        assert (wrong, unsure, blank) == (0, 0, 0)
        assert right == len([1 for it in by_id.values()
                             if it['format'] == fmt])
    text = hca.build(people, items, by_id)
    assert '| P | 9 / 9 | no |' in text
    assert 'Only one answer file' in text


def test_a_yes_sayer_is_flagged_and_not_sure_is_apart(loaded, tmp_path):
    items, by_id = loaded
    yes = {i: ('yes' if it['format'] in 'begi' else NOT_SURE_OR(it))
           for i, it in by_id.items()}
    people = hca.load_answers([_file(tmp_path, 'Y', items, yes)], items)
    hit, total = hca.attention(by_id, people[0])
    assert hit == 0 and total == 9
    assert '| Y | 0 / 9 | yes |' in hca.build(people, items, by_id)
    _r, _w, unsure, _b = hca.keyed(by_id, people, 'h')['Y']
    assert unsure == 4                                # never scored


def NOT_SURE_OR(it):
    return 'Not sure' if it['format'] in 'cdh' else '3'


def test_preference_reads_the_hidden_sides(loaded, tmp_path):
    items, by_id = loaded
    always_a = {it['item']: 'A' for it in by_id.values()
                if it['format'] == 'd'}
    people = hca.load_answers([_file(tmp_path, 'A', items, always_a)],
                              items)
    rep, side_a, n, _by = hca.preference(by_id, people)['A']
    firsts = sum(1 for it in by_id.values() if it['format'] == 'd'
                 and it['side_order'] == 'representative_first')
    assert (rep, side_a, n) == (firsts, 4, 4)


def test_agreement_and_kappa(loaded, tmp_path):
    items, by_id = loaded
    perfect = {i: _key(it) for i, it in by_id.items()}
    files = [_file(tmp_path, 'P', items, perfect),
             _file(tmp_path, 'Q', items, dict(perfect))]
    people = hca.load_answers(files, items)
    rows, (k_yn, n_yn), (k_r, _n_r) = hca.agreement(by_id, people)
    assert all(same == n for same, n in rows.values())
    assert k_yn == pytest.approx(1.0) and n_yn == 22
    assert k_r is None              # every rating the same: undefined


def test_kappa_by_hand():
    # 2x2: a 3 yes/1 no, b 2 yes/2 no; observed agreement 3/4
    pairs = [('yes', 'yes'), ('yes', 'yes'), ('yes', 'no'), ('no', 'no')]
    # po = .75, pe = .75*.5 + .25*.5 = .5, kappa = .5
    assert hca._kappa(pairs) == pytest.approx(0.5)
    assert hca._kappa([('1', '2'), ('2', '1')], ['1', '2']) \
        == pytest.approx(-1.0)


def test_other_items_are_refused(loaded, tmp_path):
    items, _by = loaded
    path = tmp_path / 'x.json'
    path.write_text(json.dumps({'items_fingerprint': 'other',
                                'annotator': {}, 'answers': []}))
    with pytest.raises(ValueError):
        hca.load_answers([str(path)], items)


def test_unnamed_people_get_a_label(loaded, tmp_path):
    items, _by = loaded
    path = _file(tmp_path, 'n', items, {}, shown='')
    assert hca.load_answers([path], items)[0]['label'] == 'annotator 1'
