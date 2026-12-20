"""The human check of Paper A (the user's redesign of 2026-12-05,
replacing the 10-minute design of #496): a fixed, seeded set of items,
written before anyone answers, so that nothing can be chosen after the
answers are seen.

    python -m lgref.bench.human_check > docs/paper-a/human-check/items.json

The same items for both annotators (the user and their mentor), about
18 minutes each, on small games only. Three parts:

PART 1, LGREF's groupings (the main part, about 10 minutes). Groups are
the DISPLAYED RULE LEVEL of the REPRESENTATIVE V2 build (a parameter,
`--representative`; V2.1, `lgref_v21_ra`, by default), the V2 build
before it, V1 (`lgref`) and, as a control, the representative's null:
its own shapes re-drawn at random (`random_matched_v21_ra` for V2.1,
`random_matched_v22` for V2.2), all at seed 0, shown blind and shuffled.
See REPRESENTATIVES.

  a  coherence, 1-5: "does this group make sense as ONE rule?"
  b  membership, yes/no: "does statement S belong with the rule this
     group implements?" (true members, and foils from another group)
  c  odd-one-out: "which statement does not belong?" (a planted
     intruder from another group, or none)
  d  pairwise preference, A/B: two methods' groupings of one rule
  e  split, yes/no: "should this group be split into separate rules?"
  f  naming, free text, optional: agreement only, never scored

PART 2, ablation references (about 3 minutes), from the blind
full-coverage variants of #505 (`probes.load_full_variants`).

  g  description check, yes/no: "is this a correct description of the
     game WITHOUT rule X?" (the variant's own summary, or a foil: the
     summary of a different rule's removal)
  h  probe items: one question on a small position, from a variant's
     own probe, whose answer the engine confirms

PART 3, grouping references (about 2 minutes).

  i  sheet membership, yes/no: "does statement S belong to rule R?" on
     Claude's provisional reference sheets (7 true, 3 foils)

Every item takes an optional free-text `comment`. The fields listed in
`hidden_from_annotators` (source, foil and intruder flags, answer keys,
side order) are never shown. The declared analysis is in the output's
`analysis` key and in docs/paper-a/protocol.md (Departures).

ELIGIBLE GROUPS. A displayed group is asked about when it has 2 to 11
statements, is not the method's setup group, and has at least one
statement that the reference sheet gives a rule other than `setup` (a
group of role declarations or of language only -- geometry and
arithmetic -- is not a rule by the user's convention of 2026-11-27). A
group several methods display is asked about once and counts for each
(`sources`). No group is used by two of the formats a, b, c, e, f.

PART 1 DEPENDS ON THE REPRESENTATIVE's FROZEN GROUPS. `representative`
and `fingerprint` record the build and the groups the items were drawn
from; if the user adopts a later V2 build, regenerate with
`--representative <method>` (the pinning test fails until then).
"""

import argparse
import hashlib
import json
import random
import sys

from lgref.bench import annotation, catalog

SEED = 0

#: Part 1: small games a reader can hold in mind.
PART1_GAMES = ('tictactoe', 'nim', 'chomp_3x3', 'synth_independent',
               'hex_3x3')
#: Parts 2 and 3: the three smallest, most familiar games.
PART2_GAMES = ('tictactoe', 'nim', 'chomp_3x3')
SHEET_GAMES = ('tictactoe', 'nim', 'chomp_3x3')

V1 = 'lgref'
V20, V21, V22 = 'lgref_v2', 'lgref_v21_ra', 'lgref_v22'

#: The representative V2 build -> (its label, the V2 build before it,
#: that build's label, the representative's random null). Add V2.3 here
#: when it exists.
REPRESENTATIVES = {
    V21: ('V2.1', V20, 'V2.0', 'random_matched_v21_ra'),
    V22: ('V2.2', V21, 'V2.1', 'random_matched_v22'),
}
DEFAULT_REPRESENTATIVE = V22


def configure(representative=DEFAULT_REPRESENTATIVE):
    """Set the sources and every per-source quota for `representative`
    (module state, so each draw below reads one plan)."""
    global REP, OTHER, RANDOM, METHODS, LABELS, COHERENCE, \
        MEMBERSHIP_TRUE, MEMBERSHIP_FOIL, ODD_INTRUDER, ODD_CLEAN, \
        PREFERENCE, SPLIT, NAMING
    if representative not in REPRESENTATIVES:
        raise ValueError('representative {!r} is not one of {}'.format(
            representative, sorted(REPRESENTATIVES)))
    label, OTHER, other_label, RANDOM = REPRESENTATIVES[representative]
    REP = representative
    METHODS = (REP, OTHER, V1, RANDOM)
    LABELS = {REP: label, OTHER: other_label, V1: 'V1 (V1.8)',
              RANDOM: 'random ({}\'s shapes)'.format(label)}
    #: Items drawn per source, per format.
    COHERENCE = ((REP, 3), (OTHER, 1), (V1, 2), (RANDOM, 2))
    MEMBERSHIP_TRUE = ((REP, 2), (OTHER, 1), (V1, 1))
    MEMBERSHIP_FOIL = ((REP, 1), (V1, 1))
    ODD_INTRUDER = (REP, OTHER, V1)
    ODD_CLEAN = (REP,)
    #: (comparator, representative shown as side A?): each comparison
    #: once each way.
    PREFERENCE = ((V1, True), (V1, False), (OTHER, True), (OTHER, False))
    SPLIT = (REP, REP, V1)
    NAMING = (REP, REP)
    _GAMES.clear()


_GAMES = {}

#: Part 3 counts per game: 7 true assignments and 3 foils.
SHEET_TRUE = (3, 2, 2)
SHEET_FOIL = (1, 1, 1)

#: Group sizes (statements shown).
MIN_GROUP, MAX_GROUP = 2, 11
ODD_HOST = (3, 6)
SPLIT_MIN = 4
PREFERENCE_MAX = 28        # statements on both sides together
#: A preference pair must differ, BY PARTITION, in at least max(3
#: statements, 20% of the smaller side): of the statements shown in the
#: pair, count those whose co-members (the other statements of its
#: group or groups) are not the same in the two groupings; a statement
#: shown on one side only counts. (The coordinator's rule for #508,
#: fixed before any answer: a pair that differs in one or two
#: statements is too subtle to judge, and a pure re-grouping counts.)
PREFERENCE_MIN_DIFF, PREFERENCE_MIN_SHARE = 3, 0.2

EXCLUDED = frozenset(['setup'])

#: Estimated seconds per item, and once per game for its rules.
SECONDS = {'a': 20, 'b': 18, 'c': 25, 'd': 45, 'e': 15, 'f': 20,
           'g': 20, 'h': 25, 'i': 12}
SECONDS_RULES_PER_GAME = 15
SECONDS_INSTRUCTIONS = 60

HIDDEN = ['source', 'sources', 'foil', 'intruder', 'intruder_statement',
          'answer_key', 'side_order', 'sides', 'sheet_rules',
          'sheet_says_split', 'change', 'shown_change', 'probe',
          'probe_role', 'statement_rules', 'host_statements']

QUESTIONS = {
    'a': 'Does this group make sense as ONE rule of the game? 1 = no, it '
         'mixes unrelated rules or is a meaningless fragment; 5 = yes, '
         'exactly one rule.',
    'b': 'Does statement S belong with the rule this group implements? '
         '(yes / no)',
    'c': 'Which statement here does not belong with the others? (one '
         'letter, or "none" if they all belong)',
    'd': 'Which of these two groupings of the same rule is better? '
         '(A / B)',
    'e': 'Should this group be split into separate rules? (yes / no)',
    'f': 'Optional: in a few words, name the rule this group implements.',
    'g': 'Is this a correct description of the game WITHOUT rule X? '
         '(yes / no)',
    'h': 'One question on the position shown, in the game WITHOUT rule '
         'X.',
    'i': 'In this game, does statement S belong to rule R? (yes / no)',
}

TITLES = {
    'a': 'Coherence', 'b': 'Membership', 'c': 'Odd one out',
    'd': 'Which grouping is better', 'e': 'Split', 'f': 'Naming',
    'g': 'Description of a removal', 'h': 'Positions',
    'i': 'Reference sheet membership'}

CONVENTION_NOTE = ('Where removing a rule would leave the player to move '
                   'with no legal move, that player passes instead (the '
                   'PASS convention of the references).')


def _rng(salt):
    """A seeded generator per draw, so that changing one format's draw
    never moves another's."""
    return random.Random('{}:{}'.format(SEED, salt))  # nosec B311: seeded


# ---- the games ----------------------------------------------------------

class Game(object):
    """One game's statements, sheet and displayed groupings."""

    def __init__(self, name):
        with catalog.as_of(*catalog.ALL_STAGES):
            self._load(name)

    def _load(self, name):
        from lgref.bench.experiments import _nodes, grouping_for
        self.name = name
        nodes = _nodes(name)
        position = {n.node_id: i for i, n in enumerate(nodes)}
        self.text = dict(annotation.statements(name))
        self.member = annotation.reference(name).membership()
        self.groups = {}
        self.setup = {}
        for method in METHODS:
            grouping = grouping_for(method, nodes, 0)
            groups = []
            for group in grouping.groups:
                g = tuple(sorted(position[s] for s in group))
                if g not in groups:
                    groups.append(g)
            self.groups[method] = groups
            setup = grouping.info.get('setup')
            self.setup[method] = tuple(sorted(
                position[s] for s in setup)) if setup else None

    def rules(self, index):
        return self.member[index] - EXCLUDED

    def is_rule_statement(self, index):
        """A statement the sheet gives a rule, and not an `init`."""
        return bool(self.rules(index)) and \
            not self.text[index].startswith('init(')

    def is_role(self, index):
        return self.text[index].startswith('role(')

    def eligible(self, method):
        return [g for g in self.groups[method]
                if MIN_GROUP <= len(g) <= MAX_GROUP
                and g != self.setup[method]
                and any(self.rules(i) for i in g)]

    def sources(self, group):
        return [m for m in METHODS if group in self.groups[m]]

    def group_rules(self, group):
        out = set()
        for i in group:
            out |= self.rules(i)
        return sorted(out)

    def pure(self, group):
        """Every statement shares one sheet rule (no language member)."""
        common = None
        for i in group:
            rules = self.rules(i)
            common = rules if common is None else common & rules
        return bool(common)

    def foreign(self, method, group):
        """Rule statements of another group of `method`, whose sheet
        rules share nothing with any statement of `group`."""
        taken = set(self.group_rules(group))
        out = set()
        for other in self.groups[method]:
            if other == group or other == self.setup[method]:
                continue
            for i in other:
                if (i not in group and self.is_rule_statement(i)
                        and not self.rules(i) & taken):
                    out.add(i)
        return sorted(out)

    def shown(self, group):
        return [{'statement': i, 'text': self.text[i]} for i in group]


def game(name):
    if name not in _GAMES:
        _GAMES[name] = Game(name)
    return _GAMES[name]


def _pick_groups(method, count, used, salt, ok=None):
    """`count` eligible groups of `method`, spread over the games (one
    game after another in a seeded order), never one in `used`."""
    rng = _rng(salt)
    games = list(PART1_GAMES)
    rng.shuffle(games)
    pools = {}
    for name in games:
        g = game(name)
        pools[name] = [grp for grp in g.eligible(method)
                       if (name, grp) not in used
                       and (ok is None or ok(g, grp))]
    picked = []
    while len(picked) < count:
        progress = False
        for name in games:
            if len(picked) == count:
                break
            pool = [grp for grp in pools[name] if (name, grp) not in used]
            if not pool:
                continue
            grp = rng.choice(pool)
            used.add((name, grp))
            picked.append((name, grp))
            progress = True
        if not progress:
            raise ValueError('{}: only {} of {} groups for {}'.format(
                method, len(picked), count, salt))
    return picked


# ---- part 1 -------------------------------------------------------------

def _group_item(name, grp, method):
    g = game(name)
    return {'game': name, 'statements': g.shown(grp),
            'source': method, 'sources': g.sources(grp),
            'sheet_rules': g.group_rules(grp)}


def part1(used=None):
    used = set() if used is None else used
    items = {}

    # c first: its hosts are the most constrained (pure, 3-6).
    c = []
    for n, method in enumerate(ODD_INTRUDER):
        (name, grp), = _pick_groups(
            method, 1, used, 'c-host-{}'.format(n),
            ok=lambda g, grp, m=method: (
                ODD_HOST[0] <= len(grp) <= ODD_HOST[1] and g.pure(grp)
                and g.foreign(m, grp)))
        g = game(name)
        rng = _rng('c-intruder-{}'.format(n))
        intruder = rng.choice(g.foreign(method, grp))
        shown = list(grp) + [intruder]
        rng.shuffle(shown)
        c.append(dict(_group_item(name, grp, method),
                      statements=_lettered(g, shown),
                      host_statements=list(grp),
                      intruder=True, intruder_statement=intruder,
                      answer_key=_letter(shown.index(intruder))))
    for n, method in enumerate(ODD_CLEAN):
        (name, grp), = _pick_groups(
            method, 1, used, 'c-clean-{}'.format(n),
            ok=lambda g, grp: ODD_HOST[0] <= len(grp) <= ODD_HOST[1] + 1)
        g = game(name)
        shown = list(grp)
        _rng('c-clean-order-{}'.format(n)).shuffle(shown)
        c.append(dict(_group_item(name, grp, method),
                      statements=_lettered(g, shown),
                      host_statements=list(grp),
                      intruder=False, intruder_statement=None,
                      answer_key='none'))
    items['c'] = c

    # e: larger groups.
    e = []
    for n, method in enumerate(SPLIT):
        (name, grp), = _pick_groups(
            method, 1, used, 'e-{}'.format(n),
            ok=lambda g, grp: len(grp) >= SPLIT_MIN)
        item = _group_item(name, grp, method)
        item['sheet_says_split'] = len(item['sheet_rules']) > 1
        e.append(item)
    items['e'] = e

    # b: a host of 3 or more; S is removed from it (true) or added.
    b, asked = [], set()
    plan = [(m, False) for m, k in MEMBERSHIP_TRUE for _ in range(k)] + \
        [(m, True) for m, k in MEMBERSHIP_FOIL for _ in range(k)]
    for n, (method, foil) in enumerate(plan):
        if foil:
            ok = (lambda g, grp, m=method: len(grp) >= 3
                  and g.foreign(m, grp))
        else:
            ok = (lambda g, grp: len(grp) >= 3 and any(
                not g.is_role(i) and not g.text[i].startswith('init(')
                for i in grp))
        (name, grp), = _pick_groups(method, 1, used,
                                    'b-host-{}'.format(n), ok=ok)
        g = game(name)
        rng = _rng('b-statement-{}'.format(n))
        if foil:
            s = rng.choice([i for i in g.foreign(method, grp)
                            if (name, i) not in asked])
            rest = list(grp)
        else:
            s = rng.choice([i for i in grp if not g.is_role(i)
                            and not g.text[i].startswith('init(')
                            and (name, i) not in asked])
            rest = [i for i in grp if i != s]
        asked.add((name, s))
        item = _group_item(name, tuple(rest), method)
        item.update({'sources': g.sources(grp), 'host_statements': list(grp),
                     'statement': s, 'text': g.text[s],
                     'statement_rules': sorted(g.rules(s)),
                     'foil': foil, 'answer_key': 'no' if foil else 'yes'})
        b.append(item)
    items['b'] = b

    # f, then a: whatever is left.
    items['f'] = [_group_item(name, grp, method)
                  for n, method in enumerate(NAMING)
                  for name, grp in _pick_groups(
                      method, 1, used, 'f-{}'.format(n),
                      ok=lambda g, grp: len(grp) >= 3)]
    a = []
    for method, count in COHERENCE:
        for name, grp in _pick_groups(method, count, used,
                                      'a-{}'.format(method)):
            a.append(_group_item(name, grp, method))
    items['a'] = a

    items['d'] = _preference()

    for key in 'abcdef':
        _rng('order-{}'.format(key)).shuffle(items[key])
    return items


def _letter(n):
    return 'ABCDEFGHIJ'[n]


def _lettered(g, order):
    return [{'letter': _letter(n), 'statement': i, 'text': g.text[i]}
            for n, i in enumerate(order)]


def _side(g, method, rule):
    """`method`'s displayed groups that hold a statement of `rule` (not
    an `init`), whole, in their display order."""
    return [grp for grp in g.groups[method]
            if any(rule in g.rules(i) and not g.text[i].startswith('init(')
                   for i in grp)]


def _statements(side):
    return set().union(*side) if side else set()


def _co_members(side):
    """{statement: frozenset of the other statements of its groups}."""
    out = {}
    for group in side:
        for s in group:
            out[s] = out.get(s, frozenset()) | (frozenset(group) - {s})
    return out


def preference_difference(mine, theirs):
    """(statements whose co-members differ, the least that is enough).
    A statement on one side only has no co-member set on the other, so
    it always counts."""
    a, b = _co_members(mine), _co_members(theirs)
    got = sum(1 for s in set(a) | set(b) if a.get(s) != b.get(s))
    need = max(PREFERENCE_MIN_DIFF,
               PREFERENCE_MIN_SHARE * min(len(_statements(mine)),
                                          len(_statements(theirs))))
    return got, need


def differs_enough(mine, theirs):
    got, need = preference_difference(mine, theirs)
    return got >= need


def _preference():
    candidates = {V1: [], OTHER: []}
    for name in PART1_GAMES:
        g = game(name)
        rules = sorted(set(r for i in g.member for r in g.rules(i)))
        for rule in rules:
            mine = _side(g, REP, rule)
            for other in candidates:
                theirs = _side(g, other, rule)
                size = sum(map(len, mine)) + sum(map(len, theirs))
                if mine and theirs and size <= PREFERENCE_MAX \
                        and differs_enough(mine, theirs):
                    candidates[other].append((name, rule, mine, theirs))
    rng = _rng('d')
    items, seen_games = [], set()
    for other, rep_first in PREFERENCE:
        pool = [c for c in candidates[other]
                if (c[0], c[1]) not in {(i['game'], i['rule'])
                                        for i in items}]
        fresh = [c for c in pool if c[0] not in seen_games]
        name, rule, mine, theirs = rng.choice(fresh or pool)
        seen_games.add(name)
        g = game(name)
        sides = {'A': (REP, mine), 'B': (other, theirs)} if rep_first \
            else {'A': (other, theirs), 'B': (REP, mine)}
        items.append({
            'game': name, 'rule': rule,
            'A': [g.shown(grp) for grp in sides['A'][1]],
            'B': [g.shown(grp) for grp in sides['B'][1]],
            'sides': {'A': sides['A'][0], 'B': sides['B'][0]},
            'side_order': ('representative_first' if rep_first
                           else 'representative_second'),
            'source': '{} vs {}'.format(REP, other),
            'sources': [REP, other]})
    return items


# ---- part 2 -------------------------------------------------------------

ROLE_WORDS = {'xplayer': 'x', 'oplayer': 'o', 'first': 'first',
              'second': 'second'}


def _coverage(name):
    from lgref.bench import probes
    _meta, changes = probes.load_full_variants(name)
    return [c for c in changes if c.kind == 'coverage']


def _variant_game(name, change):
    from lgref.bench import probes
    from lgref.bench.catalog import game_path
    with open(game_path(name)) as handle:
        base = handle.read()
    return probes._open(probes.variant_text(base, change)), \
        probes._open(base)


def part2():
    return {'g': _descriptions(), 'h': _probe_items()}


def _descriptions():
    """Two true descriptions and one foil, each on its own game."""
    rng = _rng('g')
    games = list(PART2_GAMES)
    rng.shuffle(games)
    items = []
    for n, name in enumerate(games):
        changes = [c for c in _coverage(name) if not c.reuses]
        about = rng.choice(changes)
        foil = n == len(games) - 1
        shown = rng.choice([c for c in changes if c.rule != about.rule]) \
            if foil else about
        items.append({'game': name, 'rule': about.rule,
                      'description': ' '.join(shown.summary.split()),
                      'change': about.id, 'shown_change': shown.id,
                      'foil': foil, 'answer_key': 'no' if foil else 'yes'})
    rng.shuffle(items)
    return items


def _questions(name, change):
    """Every single question a probe of `change` supports, with the
    answer the engine gives in the variant. Probes that play a move
    first are skipped: showing the position after the move would show
    the answer."""
    from lgref.bench import probes
    variant, base = _variant_game(name, change)
    out = []
    for probe in change.probes:
        if probe.get('play'):
            continue
        state = probes._state(probe['state'])
        variant.state = set(state)
        base.state = set(state)
        common = {'game': name, 'rule': change.rule, 'change': change.id,
                  'probe': probe['id'], 'probe_role': probe['role'],
                  'facts': sorted(str(probe['state']).split())}
        for exp in probe['expect']:
            if 'terminal' in exp:
                out.append(dict(common, kind='ending', answer_key=(
                    'Game ends' if variant.is_terminal()
                    else 'Game continues')))
            if 'legal' in exp:
                role, move = probes._role_and(exp['legal'])
                out.append(dict(common, kind='legality', role=role,
                                move=move, answer_key=_legal(
                                    variant, role, probes._term(move))))
            if 'moves' in exp:
                role = exp['moves']
                allowed = set(variant.legal_moves(role))
                for move in sorted(set(base.legal_moves(role)) | allowed,
                                   key=repr):
                    out.append(dict(common, kind='legality', role=role,
                                    move=_show_term(move),
                                    answer_key=_legal(variant, role, move)))
            if 'goal' in exp and variant.is_terminal():
                out.append(dict(common, kind='payoff',
                                answer_key=_winner(variant)))
    return [q for q in out if q['answer_key'] is not None]


def _legal(game_, role, move):
    return 'Legal' if move in game_.legal_moves(role) else 'Illegal'


def _winner(game_):
    from lgref.bench.wellformed import goal_values
    values = {}
    for role in game_.roles:
        got = goal_values(game_, role)
        if len(got) > 1:
            return None
        values[role] = got.pop() if got else None
    known = [v for v in values.values() if v is not None]
    if not known:
        return None
    best = max(known)
    top = [r for r, v in values.items() if v == best]
    if len(top) > 1:
        return 'Draw'
    return '{} wins'.format(ROLE_WORDS.get(top[0], top[0]))


def _show_term(term):
    if isinstance(term, str):
        return term
    return '{}({})'.format(term[0], ','.join(term[1:]))


#: The probe items: one per kind, the two legality items with opposite
#: answers, each from a different game where possible.
PROBE_PLAN = (('legality', 'Legal'), ('legality', 'Illegal'),
              ('ending', None), ('payoff', None))


def _probe_items():
    rng = _rng('h')
    pool = []
    for name in PART2_GAMES:
        for change in _coverage(name):
            pool.extend(_questions(name, change))
    items, games, changes = [], [], set()
    for kind, key in PROBE_PLAN:
        fits = [q for q in pool if q['kind'] == kind
                and (key is None or q['answer_key'] == key)
                and q['change'] not in changes]
        # A legality or ending item tests the removal itself (a changed
        # probe); a payoff item may be either.
        if kind != 'payoff':
            fits = [q for q in fits if q['probe_role'] == 'changed']
        fresh = [q for q in fits if q['game'] not in games]
        q = dict(rng.choice(fresh or fits))
        games.append(q['game'])
        changes.add(q['change'])
        q.update(_render(q))
        items.append(q)
    rng.shuffle(items)
    return items


def _render(q):
    """The position in plain words, a small board, the question and its
    options."""
    facts = q['facts']
    roles = ROLE_WORDS
    to_move = [f[len('control('):-1] for f in facts
               if f.startswith('control(')]
    mover = roles.get(to_move[0], to_move[0]) if to_move else None
    board = _BOARDS[q['game']](facts)
    if q['kind'] == 'legality':
        question = ('After removing rule "{}", is this move legal? {}'
                    .format(q['rule'], _move_words(q['game'], q['role'],
                                                   q['move'])))
        options = ['Legal', 'Illegal', 'Not sure']
    elif q['kind'] == 'ending':
        question = ('After removing rule "{}", does the game end here?'
                    .format(q['rule']))
        options = ['Game ends', 'Game continues', 'Not sure']
    else:
        players = [roles.get(r, r) for r in _ROLES[q['game']]]
        question = ('After removing rule "{}", the game has ended here. '
                    'Who wins?'.format(q['rule']))
        options = ['{} wins'.format(p) for p in players] + \
            ['Draw', 'Not sure']
    position = board + ('\n{} to move.'.format(mover) if mover else '')
    return {'position': position, 'question': question, 'options': options}


_ROLES = {'tictactoe': ('xplayer', 'oplayer'), 'nim': ('first', 'second'),
          'chomp_3x3': ('first', 'second')}


def _args(fact):
    return fact[fact.index('(') + 1:-1].split(',')


def _board_tictactoe(facts):
    cells = {}
    for f in facts:
        if f.startswith('cell('):
            m, n, w = _args(f)
            cells[(m, n)] = '.' if w == 'b' else w
    lines = ['    column 1 2 3']
    for m in '123':
        lines.append('row {}    {}'.format(m, ' '.join(
            cells.get((m, n), '?') for n in '123')))
    return '\n'.join(lines) + '\n(. is a blank cell)'


def _board_nim(facts):
    pile = [_args(f)[0] for f in facts if f.startswith('pile(')]
    return 'The pile holds {} object(s).'.format(pile[0])


def _board_chomp(facts):
    have = {tuple(_args(f)) for f in facts if f.startswith('square(')}
    lines = []
    for y in '321':
        row = []
        for x in '123':
            if (x, y) in have:
                row.append('P' if (x, y) == ('1', '1') else '#')
            else:
                row.append('.')
        lines.append('row {}    {}'.format(y, ' '.join(row)))
    lines.append('  column 1 2 3')
    return '\n'.join(lines) + ('\n(# is a square still there, . an eaten '
                               'one, P the poisoned square, still there)')


_BOARDS = {'tictactoe': _board_tictactoe, 'nim': _board_nim,
           'chomp_3x3': _board_chomp}


def _move_words(name, role, move):
    who = ROLE_WORDS.get(role, role)
    if move == 'noop':
        return '{} passes.'.format(who)
    head, args = move[:move.index('(')], move[move.index('(') + 1:-1]
    args = args.split(',')
    if head == 'mark':
        return '{} marks the cell in row {}, column {}.'.format(who, *args)
    if head == 'take':
        return '{} takes {} object(s).'.format(who, args[0])
    if head == 'bite':
        return '{} bites the square in column {}, row {}.'.format(
            who, *args)
    raise ValueError('no words for move {!r}'.format(move))


# ---- part 3 -------------------------------------------------------------

def part3():
    """`does S belong to R?` on the reference sheets, as in #497's part
    A: language, setup and `init` statements are never asked about."""
    rng = _rng('i')
    items = []
    for name, n_true, n_foil in zip(SHEET_GAMES, SHEET_TRUE, SHEET_FOIL):
        g = game(name)
        assigned = sorted(i for i in g.member if g.is_rule_statement(i))
        rules = sorted(set(r for i in g.member for r in g.rules(i)))
        shared = [i for i in assigned if len(g.rules(i)) > 1]
        picked = [rng.choice(shared)] if shared else []
        picked += rng.sample([i for i in assigned if i not in picked],
                             n_true - len(picked))
        for i in picked:
            items.append({'game': name, 'statement': i, 'text': g.text[i],
                          'rule': rng.choice(sorted(g.rules(i))),
                          'statement_rules': sorted(g.rules(i)),
                          'foil': False, 'answer_key': 'yes'})
        for i in rng.sample([i for i in assigned if i not in picked],
                            n_foil):
            items.append({'game': name, 'statement': i, 'text': g.text[i],
                          'rule': rng.choice([r for r in rules
                                              if r not in g.rules(i)]),
                          'statement_rules': sorted(g.rules(i)),
                          'foil': True, 'answer_key': 'no'})
    rng.shuffle(items)
    return items


# ---- the declared analysis ---------------------------------------------

def harder_pairs(d_items):
    """Preference items whose two sides show nearly the same statements
    (one or two, fewer than PREFERENCE_MIN_DIFF, on one side only): they
    pass the partition rule because those few statements move every
    other statement's group, so they are expected harder items. A pure
    re-grouping (no statement on one side only) is a plain difference,
    not a harder item."""
    out = []
    for item in d_items:
        a, b = [set(s['statement'] for grp in item[k] for s in grp)
                for k in 'AB']
        if 0 < len(a ^ b) < PREFERENCE_MIN_DIFF:
            out.append((item, sorted(a ^ b)))
    return out


def _harder_note(d_items):
    notes = []
    for item, diff in harder_pairs(d_items):
        what = ('whether statement(s) {} belong to the "{}" rule'
                .format(', '.join(map(str, diff)), item['rule']))
        notes.append(
            ' The {} "{}" pair ({} in this draw) is an expected harder '
            'item: its two groupings differ only in {}, a real difference '
            'under the partition measure and a fair question for a person.'
            .format(item['game'], item['rule'], item['item'], what))
    return ''.join(notes)


def analysis(d_items=()):
    """The declared analysis, naming the representative."""
    rep, other = LABELS[REP], LABELS[OTHER]
    return {
        'representative': (
            'The representative V2 build is {} (`{}`): Part 1\'s main '
            'source, compared with {} (`{}`, the V2 build before it), V1 '
            '(`{}`) and its own random null (`{}`). It is a generator '
            'parameter; if the user adopts a later V2 build, the items are '
            'regenerated before anyone answers.'.format(
                rep, REP, other, OTHER, V1, RANDOM)),
        'attention': (
            'Foil and intruder accuracy is the attention check: the share '
            'of b and i foils answered "no", of g foils answered "no", and '
            'of c intruders found, per annotator. An annotator below 2/3 on '
            'these is reported, with their other answers kept but '
            'flagged. Deliberately wrong answers (the b, g and i foils) are '
            'just under a third of their TOTAL, the user\'s rule: 6 of 19 '
            '(0.316): b 2 of 6, g 1 of 3, i 3 of 10. The c intruders (3 of '
            '4 groups, one with none) are a separate control.'),
        'a_coherence': (
            'Mean and median rating (1-5) per source: {} against {}, V1 '
            'and random ({}\'s shapes). A group several methods display '
            'counts for each source in `sources`. With 2-5 groups per '
            'source the comparison is descriptive only: no test, no claim '
            'that one method is more coherent in general; random sits as '
            'the floor a rater should give an incoherent group.'.format(
                rep, other, rep)),
        'b_membership': (
            'Accuracy against the method (yes on true members, no on '
            'foils), reported separately for true members (the endorsement '
            'of the method\'s own memberships, per source) and for foils '
            '(attention).'),
        'c_odd_one_out': (
            'Intruder found (attention, per source of the host group); on '
            'the clean {} group, the share answering "none" (endorsement), '
            'and any statement picked instead is reported by name as a '
            'possible misplaced member.'.format(rep)),
        'd_preference': (
            'The share of choices for {} over all four items and per '
            'comparator (V1, {}), read through `sides`; a side-order effect '
            '(choices for A) is reported. Four items per person: '
            'descriptive. A pair is eligible only if its two groupings '
            'differ BY PARTITION in at least max(3 statements, 20% of the '
            'smaller grouping): of the statements shown in the pair, those '
            'whose co-members (the other statements of its group) are not '
            'the same in the two groupings, a statement shown on one side '
            'only counting. A pure re-grouping of the same statements '
            'counts.'.format(rep, other) + _harder_note(d_items)),
        'e_split': (
            'The share answering "split", per source, and agreement with '
            '`sheet_says_split` (the provisional sheet gives the group more '
            'than one rule).'),
        'f_naming': (
            'Not scored. The two people\'s names are compared with each '
            'other and with `sheet_rules` by reading only, for agreement.'),
        'g_description': (
            'Endorsement rate of the ablation references: the share of true '
            'descriptions answered "yes"; the foil is an attention check.'),
        'h_probe': (
            'Accuracy against the engine\'s answer in the variant, counting '
            '"Not sure" as neither right nor wrong and reporting it apart '
            '(right / wrong / not sure, out of 4).'),
        'i_sheet': (
            'Endorsement rate of the reference sheets: the share of the '
            'sheet\'s own assignments answered "yes"; the foils are the '
            'attention check.'),
        'agreement': (
            'Between the two people, per format and overall: raw agreement '
            'on every scored item, and Cohen\'s kappa on the yes/no formats '
            'pooled (b, e, g, i: 22 items) and on the ratings (a, weighted '
            'kappa, 8 items). Kappa on so few items has a wide interval and '
            'is reported with that caveat; for c, d and h only raw '
            'agreement.'),
        'comments': (
            'Analysed qualitatively only: read for reference errors and '
            'ambiguous items, and may be quoted in the paper. Never scored, '
            'never used to change an answer.'),
        'can_claim': [
            'Two people endorse (or not) a stated share of the provisional '
            'sheets\' assignments and of the ablation references\' '
            'descriptions and probe answers, with an attention check.',
            'How two people rated a small sample of {}, {}, V1 and random '
            'groups, and which of two groupings of the same rule they '
            'preferred.'.format(rep, other),
            'Specific groups, memberships or references a person flagged, '
            'with their comment.'],
        'cannot_claim': [
            'Inter-annotator agreement on whole reference sheets: nobody '
            'labels a whole sheet. BCubed stays scored against the '
            'provisional sheets.',
            'That {} is more coherent than V1, {} or random in general: '
            '2-5 groups per source, on five small games.'.format(rep, other),
            'Anything about large games, the test set, or games other than '
            'those shown.',
            'That the references are correct: an endorsement by two people '
            'is not a proof.'],
    }


# ---- assembly ----------------------------------------------------------

def fingerprint():
    """sha256 of the representative's displayed groups on the Part 1
    games: changes whenever a refreeze changes any group the items draw
    from."""
    blob = json.dumps({name: game(name).groups[REP] for name in PART1_GAMES},
                      sort_keys=True)
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()


def _number(part, items):
    for key in sorted(items):
        for n, item in enumerate(items[key], start=1):
            item['item'] = '{}{}{:02d}'.format(part, key, n)
    return items


def timing(parts):
    counts = {}
    for items in parts.values():
        for key, rows in items.items():
            counts[key] = len(rows)
    per_format = {k: counts[k] * SECONDS[k] for k in sorted(counts)}
    games = SECONDS_RULES_PER_GAME * len(set(PART1_GAMES) | set(PART2_GAMES)
                                         | set(SHEET_GAMES))
    total = sum(per_format.values()) + games + SECONDS_INSTRUCTIONS
    return {'seconds_per_item': dict(SECONDS),
            'items': counts, 'seconds_per_format': per_format,
            'seconds_reading_rules': games,
            'seconds_instructions': SECONDS_INSTRUCTIONS,
            'seconds_total': total,
            'minutes_total': round(total / 60.0, 1)}


def build(representative=DEFAULT_REPRESENTATIVE):
    """The items. They were fixed before #575 and #579 changed nine
    games, so every game is read as it was then
    (`catalog.as_of(*catalog.ALL_STAGES)`)."""
    with catalog.as_of(*catalog.ALL_STAGES):
        return _build(representative)


def _build(representative):
    configure(representative)
    parts = {'1': _number('1', part1()), '2': _number('2', part2()),
             '3': _number('3', {'i': part3()})}
    games = sorted(set(PART1_GAMES) | set(PART2_GAMES) | set(SHEET_GAMES))
    return {
        'what': 'Paper A human check, 18-minute design (the user\'s '
                'redesign of 2026-12-05, superseding #496/#497); fixed '
                'before any answer',
        'seed': SEED,
        'command': 'python -m lgref.bench.human_check --representative {} '
                   '> docs/paper-a/human-check/items.json'.format(REP),
        'representative': REP,
        'fingerprint': fingerprint(),
        'games': {g: annotation.RULES[g] for g in games},
        'conventions': CONVENTION_NOTE,
        'sources': {m: LABELS[m] for m in METHODS},
        'formats': {k: {'title': TITLES[k], 'question': QUESTIONS[k]}
                    for k in sorted(QUESTIONS)},
        'parts': {
            '1': {'title': 'LGREF\'s groupings',
                  'items': parts['1']},
            '2': {'title': 'Ablation references (the game without a rule)',
                  'items': parts['2']},
            '3': {'title': 'Reference sheets', 'items': parts['3']}},
        'answer_format': {
            'one_record_per_item': {
                'item': 'the item id, e.g. "1a03"',
                'answer': 'a: 1-5; b, e, g, i: "yes" / "no"; c: a letter '
                          'or "none"; d: "A" / "B"; f: free text or '
                          'empty; h: one of the item\'s options',
                'comment': 'optional free text ("why?"); the page asks '
                           'for it when "Not sure" is chosen, but it '
                           'stays optional'},
            'annotator': 'name, date and minutes spent, once per file'},
        'hidden_from_annotators': sorted(HIDDEN),
        'analysis': analysis(parts['1']['d']),
        'timing': timing(parts),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--representative', default=DEFAULT_REPRESENTATIVE,
                        choices=sorted(REPRESENTATIVES),
                        help='the representative V2 build (default: '
                             '%(default)s)')
    args = parser.parse_args(argv)
    json.dump(build(args.representative), sys.stdout, indent=1,
              sort_keys=True)
    sys.stdout.write('\n')


configure()

if __name__ == '__main__':
    main()
