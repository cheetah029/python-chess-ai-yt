"""The post-freeze V2 runs (#498) are what results-v2.md shows."""

import json
import os
import re

from lgref.bench import v2_postfreeze as vp

DOC = os.path.join(os.path.dirname(__file__), '..', '..', 'docs',
                   'paper-a', 'results-v2.md')


def _block(name):
    with open(DOC) as handle:
        text = handle.read()
    return re.search(r'<!-- {0}:begin -->\n(.*?)<!-- {0}:end -->'.format(
        name), text, re.DOTALL).group(1).strip()


def test_community_table_is_the_runs():
    assert _block('community') == vp.community_table()


def test_stability_tables_are_the_runs():
    assert _block('stability') == vp.stability_tables()


def test_v20_and_v21_interventions_equal_on_every_rewrite():
    with open(os.path.join(vp.RUNS,
                           'v2_rewrite_candidates_equal.json')) as h:
        checked = json.load(h)
    assert len(checked) == 15 * 6 and all(checked.values())
