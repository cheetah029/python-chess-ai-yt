"""Reconciliation of the independent reader's 108 non-numeric decisions (#648,
docs/paper-a/v23-independent-decisions.md) with the value registry.

Each item is `matched` (an existing registry entry), `new` (added here as a choice: entry with every
field), or `disputed` (with the reason it is not a decision, or is moot). `bug` marks code that differs
from what was declared or documented. Unlisted fields take the defaults in `row()`.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SOURCE = os.path.join(REPO, 'docs', 'paper-a', 'v23-independent-decisions.md')
D23 = 'docs/paper-a/lgref-v23-declaration.md#'
D22 = 'docs/paper-a/lgref-v22-declaration.md#'
SW = 'tools/sweep3c/variants.py:'
ORDER = 'reorder (statement order); permute where literal order matters'
NAMES = 'scramble (renaming)'

# n -> overrides. status: matched (key = registry key), new, disputed (why).
OVER = {
    1: dict(priority=2, order='names and positions: node ids are name#index and some sorts read them as strings',
            exposed=ORDER + '; ' + NAMES + ' (only where a sort on ids feeds a step that is not order-free)',
            alternatives=['sort by structural signature, then content hash', 'sort by position explicitly']),
    2: dict(status='matched', key='choice:alias_first_base'),
    3: dict(cls='structural', priority=3, order='no', exposed='none', alternatives=['none: a variant has more arguments than its base, so no two can be variants of each other']),
    11: dict(bug=True, bug_why='`_collect_body_predicates` is documented as "Predicate names a body calls" but adds '
                               'fluent names from true/next/init, so a fluent and a same-named predicate merge in the '
                               'terminal closure (V1 code). It reaches V2.3 through F1, whose connectivity reads '
                               'terminal edges (#61). The depth of 1 itself is documented and was measured on Royal Chess',
             priority=2, order='names: a fluent sharing a name with a predicate', exposed=NAMES),
    12: dict(priority=2, order='possibly: each step reads the previous one', exposed='none expected',
             alternatives=['rule 3 inside the fixed-point loop', 'fluent flow after rules 1/2']),
    13: dict(status='matched', key='lgref/identify/v23.py:812:default:False', cls='varied',
             record=D23 + '## Amendment 6'),
    14: dict(cls='varied', record=D23 + '## Amendment 8'),
    16: dict(cls='varied', record=D23 + '## Amendment 4'),
    17: dict(status='matched', key='choice:class_representative'),
    18: dict(priority=2, order='possibly: fluent flow runs first', exposed='none expected',
             alternatives=['after rules 1/2', 'inside the loop']),
    20: dict(note_declared='as declared (amendment 7: "Other conditions in the bridge (guards) are not copied")'),
    21: dict(priority=2, order='names: the alphabetically first relation', exposed=NAMES,
             alternatives=["the group holding most of all callees' rules (content)", 'leave the bridge grouped',
                           'refuse when several']),
    22: dict(priority=1, order='yes: the first composition (stub occurrence order = file position) becomes raw',
             exposed=ORDER,
             alternatives=['read the union of all views in every reader', 'pick the composition with the smallest '
                           'structural hash']),
    23: dict(status='matched', key='choice:name_sorted_rewriting'),
    31: dict(status='matched', key='choice:a9_f2_test'),
    32: dict(cls='varied', record=D23 + '## Amendment 2'),
    33: dict(priority=1, order='yes, through #22 (the first view form)', exposed=ORDER,
             alternatives=['derive the vocabulary from the original statements', 'from all views']),
    34: dict(cls='varied', record=D23 + '## Amendment 2'),
    35: dict(alternatives=['max over edge kinds', 'count a mutual call once']),
    38: dict(status='matched', key='lgref/identify/graph.py:65:constant:20'),
    41: dict(status='matched', key='lgref/identify/v2.py:55:constant:0.0'),
    42: dict(status='matched', key='choice:community_detector'),
    43: dict(status='matched', key='lgref/identify/cluster.py:355:literal:0.5'),
    44: dict(status='matched', key='lgref/identify/cluster.py:365:default:True'),
    45: dict(status='matched', key='choice:min_group_size'),
    46: dict(status='matched', key='choice:seed_derivation'),
    47: dict(status='matched', key='choice:consensus_shuffle_from_input_order'),
    49: dict(alternatives=['average linkage of the share', 'cliques', '> instead of >=']),
    50: dict(status='matched', key='lgref/identify/cluster.py:125:constant:0.25'),
    53: dict(cls='varied', record=D23 + '## Amendment 12 '),
    57: dict(priority=1, order='yes: the ORDER OF LITERALS inside one statement changes its canonical form',
             exposed='permute (literal order inside a statement); reorder only if it reorders literals',
             alternatives=["canonicalise with the body sorted by shape, as v23._canonical_form does"]),
    59: dict(cls='varied', record=D23 + '## Amendment 12 '),
    61: dict(status='matched', key='choice:a9_connectivity',
             note_declared='as declared (amendment 9: "any edge, of any type")'),
    62: dict(status='matched', key='choice:consumer_keyed_wins'),
    63: dict(cls='varied', record=D23 + '## Amendment 12 ',
             alternatives=['fragments join fragments first: this is 12b pooling, which V2.3 does']),
    64: dict(status='matched', key='choice:linkage'),
    65: dict(status='matched', key='choice:secondary_tie_total_then_size'),
    66: dict(status='matched', key='choice:tie_structural_hash'),
    69: dict(status='matched', key='choice:pool_ties_go_to_pool'),
    70: dict(cls='varied', record=D23 + '## Amendment 12 '),
    73: dict(cls='varied', record=D23 + '## Amendment 12 '),
    74: dict(cls='varied', record=D23 + '## Amendment 12a⁗'),
    76: dict(bug=True, bug_why='declared (V2.2 amendment 4 (iii)) "only for fragments the tie keys leave alone"; '
                               'place_alone runs on EVERY one-statement group outside setup (v2.py:807-810), e.g. a '
                               'key with a single statement. Inherited from V2.2',
             earlier=D22 + '## Amendment 4', alternatives=['only strict-tie leftovers (as declared)', 'plurality']),
    77: dict(status='matched', key='lgref/identify/v2.py:796:literal:2'),
    78: dict(status='matched', key='choice:first_group_found'),
    79: dict(note_declared='as declared (V2.2 amendment 6 change 2 excepts only legal, next, init, goal and '
                           'terminal; role and sees definitions are included)', earlier=D22 + '## Amendment 6'),
    80: dict(earlier=D22 + '## Amendment 7'),
    81: dict(status='matched', key='choice:definitions_whole_order'),
    82: dict(status='matched', key='choice:definitions_whole_order'),
    83: dict(status='matched', key='choice:definitions_whole_order'),
    84: dict(status='matched', key='choice:definitions_whole_order'),
    85: dict(status='matched', key='choice:strays_count_then_size'),
    86: dict(priority=2, order='possibly: each step reads the previous grouping', exposed='none expected',
             alternatives=['definitions-whole before attachment', 'strays before definitions-whole']),
    87: dict(status='disputed', why='display order only: group membership does not depend on it (the index space '
                                    'it gives is read for listing and move records)'),
    88: dict(priority=2, order='possibly', exposed='none expected',
             alternatives=['attach set-aside statements before the rule level is final']),
    89: dict(status='matched', key='choice:plumbing_count_aggregation'),
    90: dict(status='matched', key='choice:tie_plumbing_lowest_callee'),
    91: dict(status='disputed', why='no alternative: a twin is by definition grouped with its live twin'),
    93: dict(status='matched', key='choice:12k_role_to_setup'),
    94: dict(status='matched', key='choice:12k_step_order',
             note_declared='as declared (amendment 12k: step 2 only when nothing uses it; step 4 "otherwise it '
                           'stays alone")'),
    97: dict(status='matched', key='choice:12k_users_all_one_group'),
    100: dict(status='disputed', why='a fixed point of shared-variable tracing: not a choice (no alternative '
                                     'computes the same reading differently)'),
    101: dict(note_declared='not declared either way: the 12k declaration does not say which statements it reads; '
                            'a choice that was never stated',
              alternatives=['read the V2.3 view forms, as every other step does']),
    103: dict(status='disputed', why='a consistency check that raises; it decides nothing'),
    104: dict(status='matched', key='choice:linkage'),
    105: dict(status='matched', key='lgref/identify/v2.py:257:literal:2'),
    108: dict(cls='varied', record='docs/paper-a/runs/sweep_3c/extra/ownership_split.json# "procedures"',
              alternatives=['delete the whole group (procedure delete_group, run on every game)'],
              note_declared='decides what a removal deletes, not any group; varied on 12k, not on the final method'),
    106: dict(status='disputed', why='candidate listing order only (the ablation pool), no membership'),
    107: dict(status='disputed', why='bookkeeping of display candidates; decides no group'),
}


def rows():
    """The 108 items as written, parsed from the independent list."""
    out = {}
    for line in open(SOURCE, encoding='utf-8'):
        m = re.match(r'(\d+)\. (.*)$', line.strip())
        if not m:
            continue
        parts = [p.strip() for p in m.group(2).split(' | ')]
        if len(parts) < 4:
            continue
        out[int(m.group(1))] = dict(where=parts[0], decides=parts[1], order_text=parts[2],
                                    alternatives_text=parts[3])
    return out


def row(n, item):
    o = dict(OVER.get(n, {}))
    status = o.get('status', 'new')
    order_yes = item['order_text'].lower().startswith('yes')
    order_names = item['order_text'].lower().startswith('names')
    d = dict(n=n, status=status, where=item['where'], decides=item['decides'],
             order=o.get('order', item['order_text']),
             exposed=o.get('exposed', ORDER if order_yes else NAMES if order_names else 'none'),
             priority=o.get('priority', 1 if order_yes else 2 if order_names else 3),
             cls=o.get('cls', 'NOT VARIED'), record=o.get('record', ''), earlier=o.get('earlier', ''),
             alternatives=o.get('alternatives', [a.strip() for a in re.split(r';', item['alternatives_text'])
                                                 if a.strip() and a.strip() != '-']),
             bug=o.get('bug', False), bug_why=o.get('bug_why', ''), declared=o.get('note_declared', ''),
             key=o.get('key', 'choice:ind_%03d' % n), why=o.get('why', ''))
    if status == 'disputed':
        d['key'] = ''
    if not d['alternatives']:
        d['alternatives'] = ['none proposed']
    return d


def table():
    return [row(n, it) for n, it in sorted(rows().items())]


if __name__ == '__main__':
    t = table()
    import collections
    print(len(t), collections.Counter(r['status'] for r in t), sum(r['bug'] for r in t))
