"""Reading GDL written in several syntaxes (issue #637).

LGREF's grouping code reads one canonical form: the project's official infix HRF, one statement per
line, `h :- b1 & b2`, `~` for "not", uppercase variables, `%` comments (`ggp.infix.parse_infix`). This
module lets a game description arrive in any of the common GDL syntaxes and turns it into exactly that
canonical text, so the grouping sees the same statements whatever syntax the author used.

Accepted (docs/paper-a/issue-637-gdl-syntaxes.md has the full table):

- **infix HRF** (ggp.stanford.edu / Epilog): `h :- b1 & b2`, `~p`, `distinct(X,Y)`, `%` comments,
  an optional `.` at the end of a statement, `|` for "or" inside a body, `<=` in place of `:-`;
- **prefix KIF** (GGP-Base, games.ggp.org): `(<= h b1 b2)`, `(not p)`, `(or a b)`, `(and a b)`,
  `(distinct ?x ?y)`, `(= ?x c)`, `?x` variables, `;` comments; case-insensitive, so folded to lowercase;
- **Prolog style**: `h :- b1, b2.`, `\\+ p` or `not(p)`, `( a ; b )` for "or", `X = c`, `X \\= Y`
  (read as distinct), uppercase or `_` variables, `%` and `/* ... */` comments.

In every syntax a statement may span several lines (it ends at a `.`, or at a line end that does not
leave an operator or a bracket open), and whitespace is free. GDL-II (`sees`, `random`) and GDL-III
(`knows`) are ordinary names here and pass through unchanged.

A body with "or" becomes one statement per branch, in order (first "or" outermost), exactly as
`docs/gdl/build_integrated.py` writes the official infix file from its prefix source.

Text that mixes two syntaxes (for example `&` and `,` both used as "and", or prefix brackets beside
`:-`) is refused with a message naming the two signals and their lines. Text that only uses features
two syntaxes share (only facts, or one-literal bodies) means the same in both and is read as infix.

Entry points: `detect(text)`, `to_canonical(text)` (the canonical infix text) and `load(path_or_text)`
(the normalised statements, as `lgref.identify.load` gives for the canonical text). `lgref.identify.load`
itself is unchanged."""

import itertools
import os
import re

INFIX, PREFIX, PROLOG = 'infix', 'prefix', 'prolog'


class SyntaxProblem(ValueError):
    """A description this module cannot read unambiguously; the message names the problem."""


# ---- prefix KIF -------------------------------------------------------------------------------------------

def _significant_start(text):
    """The first character that is not whitespace or inside a line comment (% or ;)."""
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith('%') or s.startswith(';'):
            continue
        return s[0]
    return ''


def _read_prefix(text):
    from ggp.parser import parse
    body = '\n'.join(line.split(';', 1)[0] for line in text.splitlines())
    if ':-' in body:
        n = next(i for i, line in enumerate(body.splitlines(), 1) if ':-' in line)
        raise SyntaxProblem('mixed syntax: prefix brackets (first statement) and ":-" (line %d)' % n)
    forms = parse(body.lower())
    return [_prefix_form(f) for f in forms]


def _prefix_form(form):
    """('<=', head, body...) with KIF's and/or/not kept for the expansion step."""
    if isinstance(form, tuple) and form and form[0] == '<=':
        return ('<=', form[1], _prefix_and(list(form[2:])))
    return form


def _prefix_goal(g):
    if isinstance(g, tuple) and g:
        if g[0] == 'and':
            return _prefix_and(list(g[1:]))
        if g[0] == 'or':
            return ('or',) + tuple(_prefix_goal(x) for x in g[1:])
        if g[0] == 'not':
            if len(g) != 2:
                raise SyntaxProblem('(not ...) takes one argument: %r' % (g,))
            return ('not', _prefix_goal(g[1]))
    return g


def _prefix_and(goals):
    return ('and',) + tuple(_prefix_goal(x) for x in goals)


# ---- infix and Prolog style: tokens -----------------------------------------------------------------------

_TOKEN = re.compile(r"""
    (?P<ws>[ \t\r]+)
  | (?P<nl>\n)
  | (?P<op>:-|<=|\\\+|\\=|&|,|~|\||;|\(|\)|\.(?![A-Za-z0-9_])|=)
  | (?P<name>[A-Za-z0-9_][A-Za-z0-9_\-]*)
  | (?P<quote>')
  | (?P<bad>.)
""", re.X)

_CONTINUES = {':-', '<=', '&', ',', '|', ';', '~', '\\+', '=', '\\=', '('}


def _strip_comments(text):
    text = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)
    return '\n'.join(line.split('%', 1)[0] for line in text.splitlines())


def _tokens(text):
    out, line = [], 1
    for m in _TOKEN.finditer(text):
        kind = m.lastgroup
        if kind == 'ws':
            continue
        if kind == 'nl':
            out.append(('nl', '\n', line))
            line += 1
            continue
        if kind == 'quote':
            raise SyntaxProblem('quoted names are not GDL (line %d)' % line)
        if kind == 'bad':
            raise SyntaxProblem('unexpected character %r on line %d' % (m.group(0), line))
        out.append((kind, m.group(0), line))
    return out


def _statements(tokens):
    """Split into statements: a '.' at depth 0 ends one; so does a line end at depth 0 when the statement
    is not left open by an operator and the next line does not continue it with one."""
    stmts, cur, depth, ends = [], [], 0, []
    i = 0
    while i < len(tokens):
        kind, val, line = tokens[i]
        if kind == 'nl':
            if cur and depth == 0 and cur[-1][1] not in _CONTINUES:
                j = i + 1
                while j < len(tokens) and tokens[j][0] == 'nl':
                    j += 1
                if j >= len(tokens) or tokens[j][1] not in ('&', ',', '|', ';', ':-', '<='):
                    stmts.append(cur)
                    ends.append(False)
                    cur = []
            i += 1
            continue
        if val == '(':
            depth += 1
        elif val == ')':
            depth -= 1
            if depth < 0:
                raise SyntaxProblem('unbalanced ")" on line %d' % line)
        if val == '.' and depth == 0:
            if not cur:
                raise SyntaxProblem('a "." with no statement before it on line %d' % line)
            stmts.append(cur)
            ends.append(True)
            cur = []
        elif val == '.':
            raise SyntaxProblem('a "." inside brackets on line %d' % line)
        else:
            cur.append((kind, val, line))
        i += 1
    if depth != 0:
        raise SyntaxProblem('unbalanced brackets at the end of the text')
    if cur:
        stmts.append(cur)
        ends.append(False)
    multi = any(len({t[2] for t in s}) > 1 for s in stmts)
    if multi and any(ends) and not all(ends):
        n = stmts[ends.index(False)][0][2]
        raise SyntaxProblem('statements span several lines, and some end with "." while others do not '
                            '(first without "." on line %d)' % n)
    return stmts


class _Parser(object):
    """Recursive descent over one statement's tokens; records which syntax signals it used."""

    def __init__(self, toks, signals, prolog_vars):
        self.t, self.i, self.signals, self.prolog_vars = toks, 0, signals, prolog_vars

    def peek(self):
        return self.t[self.i][1] if self.i < len(self.t) else None

    def line(self):
        return self.t[min(self.i, len(self.t) - 1)][2]

    def take(self, want=None):
        if self.i >= len(self.t):
            raise SyntaxProblem('statement ends early on line %d' % self.line())
        kind, val, line = self.t[self.i]
        if want is not None and val != want:
            raise SyntaxProblem('expected %r, found %r on line %d' % (want, val, line))
        self.i += 1
        return kind, val, line

    def sig(self, name):
        self.signals.setdefault(name, self.line())

    def term(self):
        kind, val, line = self.take()
        if kind != 'name':
            raise SyntaxProblem('expected a name, found %r on line %d' % (val, line))
        if self.peek() == '(':
            if self._is_var(val):
                raise SyntaxProblem('a variable cannot take arguments (%r, line %d)' % (val, line))
            self.take('(')
            args = [self.term()]
            while self.peek() == ',':
                self.take(',')
                args.append(self.term())
            self.take(')')
            return (val,) + tuple(args)
        if self._is_var(val):
            return self._var(val)
        return val

    def _is_var(self, name):
        return name[0].isupper() or name[0] == '_'

    def _var(self, name):
        if name[0] == '_':
            self.sig('underscore variable')
            return ('?var', name)
        return '?' + name.lower()

    def literal(self):
        if self.peek() in ('~', '\\+'):
            op = self.take()[1]
            self.sig('~' if op == '~' else '\\+')
            return ('not', self.literal())
        if self.peek() == '(':
            self.take('(')
            g = self.disjunction()
            self.take(')')
            return g
        t = self.term()
        if isinstance(t, tuple) and t[0] == 'not' and len(t) == 2:
            self.sig('not(')
            return ('not', t[1])
        if self.peek() in ('=', '\\='):
            op = self.take()[1]
            other = self.term()
            return ('=', t, other) if op == '=' else ('distinct', t, other)
        return t

    def conjunction(self):
        goals = [self.literal()]
        while self.peek() in ('&', ','):
            op = self.take()[1]
            self.sig('&' if op == '&' else ',')
            goals.append(self.literal())
        return ('and',) + tuple(goals)

    def disjunction(self):
        branches = [self.conjunction()]
        while self.peek() in ('|', ';'):
            op = self.take()[1]
            self.sig('|' if op == '|' else ';')
            branches.append(self.conjunction())
        return branches[0] if len(branches) == 1 else ('or',) + tuple(branches)

    def statement(self):
        head = self.term()
        if self.peek() is None:
            return head
        op = self.take()[1]
        if op not in (':-', '<='):
            raise SyntaxProblem('expected ":-" after the head, found %r on line %d' % (op, self.line()))
        if op == '<=':
            self.sig('<=')
        body = self.disjunction()
        if self.peek() is not None:
            raise SyntaxProblem('unexpected %r on line %d' % (self.peek(), self.line()))
        return ('<=', head, body)


_INFIX_SIGNALS = ('&', '~', '|')
_PROLOG_SIGNALS = (',', '\\+', 'not(', ';', 'underscore variable')


def _read_text(text):
    stmts = _statements(_tokens(_strip_comments(text)))
    signals = {}
    forms = [_Parser(s, signals, None).statement() for s in stmts]
    inf = [s for s in _INFIX_SIGNALS if s in signals]
    pro = [s for s in _PROLOG_SIGNALS if s in signals]
    if inf and pro:
        a, b = inf[0], pro[0]
        raise SyntaxProblem('mixed syntax: infix %r (line %d) and Prolog-style %r (line %d)'
                            % (a, signals[a], b, signals[b]))
    for x, y in (('&', ','), ('~', '\\+'), ('|', ';')):
        if x in signals and y in signals:
            raise SyntaxProblem('mixed syntax: %r (line %d) and %r (line %d)' % (x, signals[x], y, signals[y]))
    return (PROLOG if pro else INFIX), forms


# ---- expansion to the canonical forms ---------------------------------------------------------------------

def _dnf(goal):
    """A body goal as a list of conjunctions (each a list of literals), "or" branches in order."""
    if isinstance(goal, tuple) and goal and goal[0] == 'and':
        parts = [_dnf(g) for g in goal[1:]]
        return [sum(combo, []) for combo in itertools.product(*parts)]
    if isinstance(goal, tuple) and goal and goal[0] == 'or':
        return [conj for g in goal[1:] for conj in _dnf(g)]
    if isinstance(goal, tuple) and goal and goal[0] == 'not':
        inner = _dnf(goal[1])
        if len(inner) != 1 or len(inner[0]) != 1:
            raise SyntaxProblem('"not" over a conjunction or disjunction is not GDL: %r' % (goal,))
        return [[('not', inner[0][0])]]
    return [[goal]]


def _rename(form):
    """Give underscore and anonymous variables names that the canonical infix can carry (uppercase
    first letter) and that cannot clash with the statement's other variables."""
    taken = set()

    def walk(t):
        if isinstance(t, tuple):
            if t[:1] == ('?var',):
                return
            for x in t:
                walk(x)
        elif isinstance(t, str) and t.startswith('?'):
            taken.add(t)
    walk(form)
    names, count = {}, [0]

    def fresh(base):
        k = 1
        while '?%s%d' % (base, k) in taken:
            k += 1
        taken.add('?%s%d' % (base, k))
        return '?%s%d' % (base, k)

    def sub(t):
        if isinstance(t, tuple):
            if t[:1] == ('?var',):
                name = t[1]
                if name == '_':
                    return fresh('anon')
                if name not in names:
                    names[name] = fresh('u' + re.sub(r'[^a-z0-9]', '', name.lower()) + 'v')
                return names[name]
            return tuple(sub(x) for x in t)
        return t
    return sub(form)


def _expand(forms):
    out = []
    for f in forms:
        f = _rename(f)
        if isinstance(f, tuple) and f and f[0] == '<=':
            head = f[1]
            body = f[2] if len(f) > 2 else ('and',)
            if len(f) > 3:
                body = ('and',) + tuple(f[2:])
            for conj in _dnf(body):
                out.append(('<=', head) + tuple(conj))
        else:
            out.append(f)
    return out


# ---- entry points -----------------------------------------------------------------------------------------

def detect(text):
    """INFIX, PREFIX or PROLOG; raises SyntaxProblem for mixed or unreadable text."""
    if _significant_start(text) == '(':
        _read_prefix(text)
        return PREFIX
    return _read_text(text)[0]


def to_canonical(text):
    """The canonical infix text (one statement per line) for a description in any accepted syntax."""
    from ggp.infix import forms_to_infix_lines
    if _significant_start(text) == '(':
        forms = _read_prefix(text)
    else:
        forms = _read_text(text)[1]
    return '\n'.join(forms_to_infix_lines(_expand(forms))) + '\n'


def load(path_or_text):
    """The normalised statements (`lgref.identify.clauses.normalize`) of a description in any accepted
    syntax: a path to a file, or the text itself."""
    from ggp.infix import parse_infix
    from lgref.identify.clauses import normalize
    text = path_or_text
    if '\n' not in path_or_text and os.path.exists(path_or_text):
        with open(path_or_text) as handle:
            text = handle.read()
    return normalize(parse_infix(to_canonical(text)))
