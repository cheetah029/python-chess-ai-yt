"""Paper A's held-out games stay unseen: no grouping method may run on
them until V2.3 is frozen (the user's decision, 2026-12-08; plan in
docs/paper-a/finish-plan-2026-12-08.md).

Every grouping entry point (`lgref.identify.graph.ClauseGraph`, which
V1, V2 and the `lgref identify` command build, and
`lgref.bench.methods.run`, which every bench method goes through) calls
`refuse_heldout(nodes)`. It fingerprints the statements and raises
`HeldOutGame` when they are one of the held-out games, unless the
declared final run is under way.

THE FINGERPRINT does not depend on statement order, goal order,
argument order or names: every statement is reduced to its SHAPE (GDL
keywords kept, every other symbol '#', every variable '?', the parts of
each compound term sorted), and the sorted list of shapes is hashed. So
a reordered, renamed or argument-permuted copy of a held-out game (the
bench's `scramble`, `reorder` and `permute` rewrites) is refused too.
Rewrites that change the statement count (`extract`, `inline`,
`duplicate`) change the fingerprint: the guard is a safeguard against
running a held-out game by mistake, not against a deliberate disguise.

THE FINAL RUN is permitted only when BOTH hold:
- `docs/paper-a/heldout-final-run.md` exists and names, on a line
  `Frozen commit: <40-character SHA>`, the frozen V2.3 commit;
- the environment variable LGREF_HELDOUT_FINAL_RUN equals that SHA.
Listing statements (`clauses.load`), simulators, well-formedness and
probe checks never call the guard: they group nothing.
"""

import functools
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FINGERPRINTS = os.path.join(HERE, 'heldout_fingerprints.json')
DECLARATION = os.path.join(REPO, 'docs', 'paper-a', 'heldout-final-run.md')
ENV = 'LGREF_HELDOUT_FINAL_RUN'

#: Words a behaviour-preserving renaming never changes.
KEYWORDS = frozenset(['<=', 'not', 'or', 'and', 'true', 'next', 'init',
                      'legal', 'does', 'goal', 'terminal', 'role',
                      'distinct', 'sees', 'random', 'knows', 'base',
                      'input'])


class HeldOutGame(RuntimeError):
    """A grouping method was asked to run on a held-out game."""


def _shape(form):
    """A statement's shape: GDL keywords kept, every other symbol '#',
    every variable '?', and the parts of each compound term sorted, so
    neither names, nor argument order, nor goal order change it."""
    if isinstance(form, (list, tuple)):
        if not form:
            return '()'
        head = _shape(form[0])
        parts = sorted(_shape(f) for f in form[1:])
        return '(' + ' '.join([head] + parts) + ')'
    if form in KEYWORDS:
        return form
    if isinstance(form, str) and form.startswith('?'):
        return '?'
    return '#'


def fingerprint_forms(forms):
    """SHA-256 of the sorted statement shapes."""
    shapes = sorted(_shape(f) for f in forms)
    return hashlib.sha256('\n'.join(shapes).encode('utf-8')).hexdigest()


def fingerprint(nodes):
    return fingerprint_forms(n.raw for n in nodes)


@functools.lru_cache(maxsize=1)
def _heldout():
    if not os.path.exists(FINGERPRINTS):
        return {}
    with open(FINGERPRINTS) as handle:
        return json.load(handle)


def final_run_permitted():
    """Whether the declared final run is under way (see module doc)."""
    if not os.path.exists(DECLARATION):
        return False
    with open(DECLARATION) as handle:
        found = re.search(r'^Frozen commit: ([0-9a-f]{40})\s*$',
                          handle.read(), re.MULTILINE)
    return bool(found) and os.environ.get(ENV) == found.group(1)


def refuse_heldout(nodes):
    """Raise HeldOutGame if `nodes` is a held-out game and the final run
    is not permitted."""
    nodes = list(nodes)
    if not nodes or not hasattr(nodes[0], 'raw'):
        return
    names = {v: k for k, v in _heldout().items()}
    game = names.get(fingerprint(nodes))
    if game and not final_run_permitted():
        raise HeldOutGame(
            '{} is a Paper A held-out game: no grouping method may run on '
            'it until V2.3 is frozen and the declared final run '
            '(docs/paper-a/heldout-final-run.md, {}) is under way.'.format(
                game, ENV))
