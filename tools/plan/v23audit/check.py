"""Checks of V2.3's value registry (#648), used by lgref/tests/test_v23_value_registry.py."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import extract  # noqa: E402

CLASSES = ('varied', 'structural', 'moot', 'being screened', 'NOT VARIED')
CHOICE_KEYS = ('choice:community_detector', 'choice:linkage', 'choice:consensus', 'choice:edge_types',
               'choice:order', 'choice:min_group_size', 'choice:a9_connectivity', 'choice:a9_split_scope',
               'choice:a9_piece_2plus', 'choice:a9_reattach', 'choice:a9_f2_test', 'choice:a2_plumbing_tie',
               'choice:12k_users_all_one_group', 'choice:12k_step_order', 'choice:12k_role_to_setup',
               'choice:louvain_threshold')


#: The non-numeric decisions (tie-breaks, aggregations, which side wins, seed derivation); each needs
#: where, order dependence, exposing rewrites, alternatives and a priority.
NONNUMERIC_KEYS = (
    'choice:tie_plumbing_lowest_callee', 'choice:alias_first_base', 'choice:first_group_found',
    'choice:consensus_shuffle_from_input_order', 'choice:name_sorted_rewriting', 'choice:class_representative',
    'choice:tie_structural_hash', 'choice:secondary_tie_total_then_size', 'choice:definitions_whole_order',
    'choice:strays_count_then_size', 'choice:pool_ties_go_to_pool', 'choice:consumer_keyed_wins',
    'choice:plumbing_count_aggregation', 'choice:seed_derivation')
CHOICE_KEYS = CHOICE_KEYS + NONNUMERIC_KEYS


def item_key(it):
    return '%s:%d:%s:%s' % (it['file'], it['line'], it['kind'], it['value'])


def unregistered(registry, root=REPO):
    """Keys of literals on the registry's traced lines that have no entry (deduplicated as the
    builder does: a signature literal registered as a default, a module-assignment literal
    registered as a constant)."""
    items = extract.extract({'lines': registry['lines']}, root=root)
    have = {e['key'] for e in registry['items']}
    defaults = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'default'}
    constants = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'constant'}
    out = []
    for it in items:
        k3 = (it['file'], it['line'], it['value'])
        if it['kind'] == 'literal' and (k3 in constants or (it['role'] == 'signature' and k3 in defaults)):
            continue
        if it['kind'] == 'literal' and it['role'] == 'signature' and item_key(it) in have:
            continue
        if item_key(it) not in have:
            out.append(item_key(it))
    return out


def stale(registry, root=REPO):
    """Entries whose file line no longer reads as recorded."""
    out = []
    for e in registry['items']:
        if e['kind'] == 'choice':
            continue
        path = os.path.join(root, e['file'])
        text = open(path).read().split('\n') if os.path.exists(path) else []
        if e['line'] > len(text) or text[e['line'] - 1].strip()[:200] != e['source']:
            out.append(e['key'])
    return out


def record_exists(record, root=REPO):
    if record.startswith('tools/sweep3c/variants.py:'):
        prefix = record.split(':', 1)[1]
        sys.path.insert(0, root)
        from tools.sweep3c import variants
        return any(n.startswith(prefix) for n in variants.build())
    path, _, anchor = record.partition('#')
    full = os.path.join(root, path)
    if not os.path.exists(full):
        return False
    return not anchor or any(line.startswith(anchor) for line in open(full, encoding='utf-8'))


def problems(registry, root=REPO):
    """Every reason the registry is incomplete or wrong; empty when it is right."""
    out = ['unregistered: ' + k for k in unregistered(registry, root)]
    out += ['stale line: ' + k for k in stale(registry, root)]
    keys = {e['key'] for e in registry['items']}
    out += ['missing choice: ' + k for k in CHOICE_KEYS if k not in keys]
    for e in registry['items']:
        if e['key'] in NONNUMERIC_KEYS:
            for field in ('where', 'order', 'exposed', 'alternatives', 'priority'):
                if not e.get(field):
                    out.append('non-numeric choice without %s: %s' % (field, e['key']))
        if e['cls'] not in CLASSES:
            out.append('bad class %r: %s' % (e['cls'], e['key']))
        if e['cls'] == 'varied' and not (e.get('record') and record_exists(e['record'], root)):
            out.append('varied without an existing record: %s (%s)' % (e['key'], e.get('record')))
        if e['cls'] == 'NOT VARIED' and not e.get('disclosed'):
            out.append('NOT VARIED without a disclosure: ' + e['key'])
        if e.get('earlier') and not record_exists(e['earlier'], root):
            out.append('earlier record missing: %s (%s)' % (e['key'], e['earlier']))
        if not e.get('note'):
            out.append('no note: ' + e['key'])
    return out
