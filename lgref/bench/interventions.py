"""Turn any method's grouping into interventions, the same way for all.

One intervention per group. Two procedures:

  ownership     the production procedure (#313). The groups are made
                into `CandidateRule`s and split by
                `lgref.identify.cluster.assign_ownership`: statements the
                group OWNS are deleted, its GUARDS are relaxed at their
                call sites, and statements something outside the group
                needs are kept. The split is structural -- head kinds,
                body literals, variable binding -- and reads no name and
                no label, so applying it to a baseline's groups gives the
                baseline the same intervention builder LGREF has.
  delete_group  delete every statement of the group, shared members
                included; relax nothing. The crude procedure, reported
                beside the first so the ownership split's contribution
                is visible.

An intervention that removes and relaxes nothing is EMPTY. It is
attempted (it is one of the method's groups) but it is not a valid
intervention, because it does not intervene: counting it valid would
let a method raise its valid rate by proposing groups nothing can be
removed from.
"""

from lgref.identify.cluster import CandidateRule, assign_ownership
from lgref.identify.graph import ClauseGraph
from lgref.identify.intervention import ablate_forms, removed_by_ablation

PROCEDURES = ('ownership', 'delete_group')


class Intervention(object):
    __slots__ = ('group', 'removed', 'relaxed', 'text', 'procedure',
                 'protected', 'error')

    def __init__(self, group, removed, relaxed, text, procedure,
                 protected=()):
        self.group = group
        self.removed = frozenset(removed)
        self.relaxed = dict(relaxed)
        self.text = text
        self.procedure = procedure
        #: statements of the group KEPT because something outside it
        #: needs them -- the ownership split's repair (#313)
        self.protected = frozenset(protected)
        #: why building it failed (V2.2's displayed-group candidates
        #: only; such an intervention is empty, so never an ablation)
        self.error = None

    @property
    def empty(self):
        return not self.removed and not self.relaxed

    def __repr__(self):
        return '<Intervention g{} -{} ~{}>'.format(
            self.group, len(self.removed),
            sum(len(v) for v in self.relaxed.values()))


def to_text(forms):
    from ggp.infix import forms_to_infix_lines
    return '\n'.join(forms_to_infix_lines(forms)) + '\n'


def build(nodes, grouping, procedure='ownership'):
    """[Intervention], one per group of `grouping`, in group order."""
    if procedure not in PROCEDURES:
        raise ValueError('procedure must be one of {}'.format(PROCEDURES))
    if getattr(grouping, 'candidates', None) is not None:
        return build_candidates(nodes, grouping, procedure)
    out = []
    if procedure == 'delete_group':
        for index, group in enumerate(grouping.groups):
            forms = ablate_forms(nodes, set(group))
            out.append(Intervention(index, group, {}, to_text(forms),
                                    procedure))
        return out
    graph = ClauseGraph(nodes)
    rules = []
    for index, (group, core) in enumerate(zip(grouping.groups,
                                              grouping.core)):
        rules.append(CandidateRule('G{:03d}'.format(index), core,
                                   set(group) - set(core), graph))
    if (grouping.info or {}).get('copies') or (grouping.info or {}).get('twins'):
        from lgref.identify.v2 import OwnershipIndex   # the same split, a helper written twice read as one
        split = OwnershipIndex(nodes, grouping.info).split
        context = [(rule.clause_ids, rule.shared_clause_ids) for rule in rules]
        rules = [split(core, shared, context) for core, shared in context]
    else:
        assign_ownership(rules, graph)
    for index, rule in enumerate(rules):
        removed, relaxed = removed_by_ablation(rule)
        forms = ablate_forms(nodes, removed, relaxed)
        out.append(Intervention(index, removed, relaxed, to_text(forms),
                                procedure, rule.protected_clause_ids))
    return out


def _key(removed, relaxed):
    return (frozenset(removed),
            tuple(sorted((c, tuple(sorted(i))) for c, i in relaxed.items())))


def build_candidates(nodes, grouping, procedure='ownership'):
    """V2's interventions (#423, C4), one per candidate, in candidate
    order; `Intervention.group` is the candidate's index.

    A LEAF (C1: a single statement, with no context) is deleted, under
    either procedure. Every other candidate -- a merge, a community or a
    name-token group, of any size -- is split by ownership (`ownership`)
    against its own context, the units of the level it comes from, or
    deleted whole (`delete_group`).

    PRE-TEST CORRECTION (#423, lgref-v2-freeze.md): the proposal's C4
    text deletes every one-statement candidate. That contradicts its own
    accounting (E8): Corridor `no_blocking` is reached by a ONE-statement
    name-token group, `clear`, whose ownership split also relaxes its
    guard test at the two `legal` statements -- one unit at the
    name-token level, two at the leaf level. So only the leaves are
    deleted-only. An intervention identical to an earlier one
    of the same procedure (same deletions, same relaxations) is left out,
    so its candidate index is skipped: look an intervention up by its
    `group`, never by its position in the list.
    """
    from lgref.identify.v2 import OwnershipIndex
    index = None
    out, seen = [], set()
    for number, candidate in enumerate(grouping.candidates):
        if candidate.level == 'display':
            # V2.2 (#499): a displayed group as an extra candidate. Its
            # build must never raise: a failure is recorded as an empty
            # intervention (invalid, never a closest ablation) that
            # names the error, and the run goes on.
            try:
                item = _one(nodes, grouping, candidate, number, procedure,
                            index)
            except Exception as error:            # noqa: BLE001
                failed = Intervention(number, (), {}, '', procedure)
                failed.error = '{}: {}'.format(type(error).__name__, error)
                out.append(failed)
                continue
            index = item[1]
            item = item[0]
            key = _key(item.removed, item.relaxed)
            if key in seen:
                continue
            seen.add(key)
            out.append(item)
            continue
        statements = candidate.statements
        protected = ()
        if procedure == 'delete_group' or candidate.context is None:
            removed, relaxed = set(statements), {}
        else:
            if index is None:
                index = OwnershipIndex(nodes, grouping.info)
            rule = index.split(candidate.core, candidate.shared,
                               grouping.contexts[candidate.context])
            removed, relaxed = removed_by_ablation(rule)
            protected = rule.protected_clause_ids
        key = _key(removed, relaxed)
        if key in seen:
            continue
        seen.add(key)
        forms = ablate_forms(nodes, set(removed), relaxed or None)
        out.append(Intervention(number, removed, relaxed, to_text(forms),
                                procedure, protected))
    return out


def _one(nodes, grouping, candidate, number, procedure, index):
    """(Intervention, ownership index) for one displayed-group candidate
    (V2.2): split by ownership against its context, the rule level, or
    deleted whole."""
    from lgref.identify.v2 import OwnershipIndex
    protected = ()
    if procedure == 'delete_group':
        removed, relaxed = set(candidate.statements), {}
    else:
        if index is None:
            index = OwnershipIndex(nodes, grouping.info)
        rule = index.split(candidate.core, candidate.shared,
                           grouping.contexts[candidate.context])
        removed, relaxed = removed_by_ablation(rule)
        protected = rule.protected_clause_ids
    forms = ablate_forms(nodes, set(removed), relaxed or None)
    return (Intervention(number, removed, relaxed, to_text(forms),
                         procedure, protected), index)
