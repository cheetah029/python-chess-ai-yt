"""C6 of LGREF V2 (#423): a reference-free ranking of V2's interventions,
and V2 scored on its top k, k equal to V1's group count, so that V2
cannot win by trying more (`docs/paper-a/lgref-v2-declaration.md`).

THE RANKING reads only what an intervention does to the unmodified
game, never a reference ablation:

  1. valid interventions that change something come first; invalid,
     empty and inert ones last;
  2. then by FOCUS, the largest share of the changed atoms in one action
     type (`ablation_metrics.scatter`, `concentration`), highest first;
  3. ties by TIE_BREAK (open in the declaration, fixed on the
     development set), then by candidate order.

THE BUDGET, per game and procedure: k = the number of V1's (`lgref`)
interventions there. The top k of V2's rows are copied under the label
`lgref_v2_top_k` and scored like any method's rows.
"""

import copy

TIE_BREAKS = ('fewer_atoms', 'more_atoms', 'candidate_order')

#: Open in the declaration; FIXED on the development set by the declared
#: rule: every tie break scores +11 (budget-matched V2 against V1,
#: ownership, Metric 1, wins minus losses over the 12 rules), so the
#: declared tie rule keeps 'fewer_atoms' (docs/paper-a/runs/
#: v2_exp1_dev.json; lgref-v2-freeze.md).
TIE_BREAK = 'fewer_atoms'

LABEL = 'lgref_v2_top_k'

#: The row fields the ranking may read. Every one is measured against the
#: unmodified game only; `changes_by_ref` (the references) is never read.
RANK_FIELDS = ('valid', 'empty', 'changes', 'scatter', 'n_changed_atoms',
               'group')


def rank_key(row, tie_break=None):
    tie_break = tie_break or TIE_BREAK
    if tie_break not in TIE_BREAKS:
        raise ValueError('tie break must be one of {}'.format(TIE_BREAKS))
    focus = (row.get('scatter') or {}).get('concentration')
    usable = bool(row['valid'] and not row['empty'] and row['changes']
                  and focus is not None)
    atoms = row.get('n_changed_atoms') or 0
    tie = {'fewer_atoms': atoms, 'more_atoms': -atoms,
           'candidate_order': 0}[tie_break]
    return (0 if usable else 1, -(focus or 0.0) if usable else 0.0,
            tie if usable else 0, row['group'])


def budget(record, game, procedure, budget_method='lgref'):
    """k: V1's number of interventions on `game` under `procedure`."""
    return sum(1 for r in record['rows']
               if r['game'] == game and r['procedure'] == procedure
               and r['method'] == budget_method and r.get('draw') is None)


def top_k_rows(record, method='lgref_v2', budget_method='lgref',
               label=LABEL, tie_break=None):
    """The top-k rows of `method` per (game, procedure), relabelled."""
    by_unit = {}
    for row in record['rows']:
        if row['method'] == method and row.get('draw') is None:
            by_unit.setdefault((row['game'], row['procedure']),
                               []).append(row)
    out = []
    for (game, procedure), rows in sorted(by_unit.items()):
        k = budget(record, game, procedure, budget_method)
        ranked = sorted(rows, key=lambda r: rank_key(r, tie_break))
        for row in ranked[:k]:
            new = copy.deepcopy(row)
            new['method'] = label
            out.append(new)
    return out


def with_top_k(record, **kw):
    """A copy of `record` with the budget-matched rows added."""
    out = dict(record)
    out['rows'] = list(record['rows']) + top_k_rows(record, **kw)
    return out
