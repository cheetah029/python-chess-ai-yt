"""Reading GDL written in several syntaxes, also mixed within one file (issue #637).

LGREF's grouping code reads one canonical form: the project's official infix HRF, one statement per
line, `h :- b1 & b2`, `~` for "not", uppercase variables, `%` comments (`ggp.infix.parse_infix`). This
module lets a game description arrive in any of the common GDL syntaxes, or in a mix of them, and
turns it into exactly that canonical text, so the grouping sees the same statements whatever syntax
the author used.

**Per statement.** The syntax is decided for each statement, not for the file:
- a statement that starts with `(` is **prefix KIF**: `(<= h b1 b2)`, `(not p)`, `(or a b)`,
  `(and a b)`, `(distinct ?x ?y)`, `(= ?x c)`, `?x` variables. KIF is case-insensitive, so the names
  in a prefix statement are folded to lowercase (variables are lowercase internally in every syntax);
- any other statement is **infix or Prolog style**, and their operators may be mixed freely:
  `:-` or `<=`; `&` or `,` for "and"; `~p`, `not p`, `not(p)` or `\\+ p` for "not"; `|`, `;`, `or`
  or `or(a, b)` for "or"; brackets for grouping; `X = c` and `X \\= Y` (read as distinct). Variables
  are uppercase or `_`-initial names (`_` alone is anonymous), or `?x`, but one convention per
  statement. Names keep their case.

**Statement ends.** A statement ends at a `.` outside brackets, at the closing bracket of a prefix
statement, or at a line end outside brackets when it is not left open by an operator and the next line
does not continue it with one (`&`, `,`, `|`, `or`, `:-`, `<=`). Whitespace is free; lines may end in
CRLF.

**Comments.** `%` to the end of the line, and `/* ... */`, anywhere. `;` is a comment or "or" by place:
- inside an infix/Prolog statement, after a literal on the same line or inside brackets: **"or"**;
- at the start of a line, or after a complete prefix statement, or inside a prefix statement:
  **a comment**;
- refused as ambiguous: a line starting with `;` directly after a line that ended an infix/Prolog
  statement without a `.` (it could be a comment, or "or" continuing that statement). Write `%` for
  the comment, end the statement with `.`, or put the `;` at the end of the previous line.

**Spelling.** One name must be spelled the same way everywhere. If a constant or predicate appears in
two spellings that differ only by case (`White` and `white`, or `ROLE` in one prefix statement and
`role` in another), the text is refused, instead of guessing whether they are the same name.

A body with "or" becomes one statement per branch, in order (first "or" outermost), exactly as
`docs/gdl/build_integrated.py` writes the official infix file from its prefix source. GDL-II
(`sees`, `random`) and GDL-III (`knows`) are ordinary names and pass through unchanged.

Entry points: `detect(text)` (which syntaxes the statements use), `to_canonical(text)` (the canonical
infix text) and `load(path_or_text)` (the normalised statements, as `lgref.identify.load` gives for
the canonical text). `lgref.identify.load` itself is unchanged and still reads only the official
form."""

import itertools
import os
import re

INFIX, PREFIX, PROLOG, MIXED = 'infix', 'prefix', 'prolog', 'mixed'


class SyntaxProblem(ValueError):
    """A description this module cannot read unambiguously; the message names the problem and line."""


# ---- splitting the text into statements -------------------------------------------------------------------

_TOKEN = re.compile(r"""
    (?P<ws>[ \t\r]+)
  | (?P<op>:-|<=|\\\+|\\=|&|,|~|\||;|\(|\)|\.(?![A-Za-z0-9_])|=)
  | (?P<name>\??[A-Za-z0-9_][A-Za-z0-9_\-]*)
  | (?P<quote>['"])
  | (?P<bad>[^\n])
""", re.X)

_OPEN_AFTER = {':-', '<=', '&', ',', '|', ';', '~', '\\+', '=', '\\=', '(', 'or', 'not'}
_CONTINUE_WITH = re.compile(r'(:-|<=|&|,|\||or\b)')


def _blank_comments(text):
    """`/* ... */` and `%` comments replaced by spaces (line structure kept)."""
    text = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)
    return re.sub(r'%[^\n]*', lambda m: ' ' * len(m.group(0)), text)


def _skip_to_eol(text, i):
    j = text.find('\n', i)
    return len(text) if j < 0 else j


def _split(text):
    """[(kind, payload, line)]: kind 'prefix' (payload: the statement's text) or 'text' (its tokens)."""
    text = _blank_comments(text.replace('\r\n', '\n'))
    n, i, line = len(text), 0, 1
    out = []
    last_text_open_end = None              # line of the last text statement ended by a line end
    while i < n:
        c = text[i]
        if c == '\n':
            line += 1
            i += 1
            continue
        if c in ' \t\r':
            i += 1
            continue
        if c == ';':
            if last_text_open_end is not None and last_text_open_end == line - 1:
                raise SyntaxProblem(
                    'line %d starts with ";" right after line %d ended a statement without ".": it could be a '
                    'comment or "or" continuing that statement. Write "%%" for a comment, end the statement '
                    'with ".", or put the ";" at the end of line %d' % (line, line - 1, line - 1))
            i = _skip_to_eol(text, i)
            continue
        if c == '(':
            start, depth, j, buf = line, 0, i, []
            while j < n:
                ch = text[j]
                if ch == ';':
                    j = _skip_to_eol(text, j)
                    continue
                if ch == '\n':
                    line += 1
                elif ch == '(':
                    depth += 1
                elif ch == ')':
                    depth -= 1
                    if depth == 0:
                        buf.append(ch)
                        j += 1
                        break
                buf.append(ch)
                j += 1
            if depth != 0:
                raise SyntaxProblem('the prefix statement starting on line %d has unbalanced brackets' % start)
            k = j
            while k < n and text[k] in ' \t':
                k += 1
            if k < n and text[k] == '.':
                j = k + 1
            out.append(('prefix', ''.join(buf), start))
            last_text_open_end = None
            i = j
            continue
        toks, start, depth, ended_by_dot = [], line, 0, False
        while i < n:
            if text[i] == '\n':
                if toks and depth == 0 and toks[-1][1] not in _OPEN_AFTER:
                    k, kline = i, line
                    while k < n and text[k] in ' \t\r\n':
                        if text[k] == '\n':
                            kline += 1
                        k += 1
                    if not (k < n and _CONTINUE_WITH.match(text, k)):
                        break
                line += 1
                i += 1
                continue
            m = _TOKEN.match(text, i)
            kind, val = m.lastgroup, m.group(0)
            i = m.end()
            if kind == 'ws':
                continue
            if kind == 'quote':
                raise SyntaxProblem('quoted names are not GDL (line %d)' % line)
            if kind == 'bad':
                raise SyntaxProblem('unexpected character %r on line %d' % (val, line))
            if val == '(':
                depth += 1
            elif val == ')':
                depth -= 1
                if depth < 0:
                    raise SyntaxProblem('unbalanced ")" on line %d' % line)
            elif val == '.':
                if depth:
                    raise SyntaxProblem('a "." inside brackets on line %d' % line)
                ended_by_dot = True
                break
            toks.append((kind, val, line))
        if depth != 0:
            raise SyntaxProblem('the statement starting on line %d has unbalanced brackets' % start)
        if not toks:
            if ended_by_dot:
                raise SyntaxProblem('a "." with no statement before it on line %d' % line)
            continue
        out.append(('text', toks, start))
        last_text_open_end = None if ended_by_dot else line
    return out


# ---- prefix statements ------------------------------------------------------------------------------------

def _read_prefix(payload, line, spell):
    from ggp.parser import parse
    for name in re.findall(r'[^\s()]+', payload):
        if not name.startswith('?'):
            spell.setdefault(name.lower(), {}).setdefault(name, line)
    forms = parse(payload.lower())
    if len(forms) != 1:
        raise SyntaxProblem('the prefix statement on line %d is not one form' % line)
    form = forms[0]
    if isinstance(form, tuple) and form and form[0] == '<=':
        return ('<=', form[1], _prefix_and(list(form[2:]), line))
    return form


def _prefix_goal(g, line):
    if isinstance(g, tuple) and g:
        if g[0] == 'and':
            return _prefix_and(list(g[1:]), line)
        if g[0] == 'or':
            return ('or',) + tuple(_prefix_goal(x, line) for x in g[1:])
        if g[0] == 'not':
            if len(g) != 2:
                raise SyntaxProblem('(not ...) takes one argument (line %d)' % line)
            return ('not', _prefix_goal(g[1], line))
    return g


def _prefix_and(goals, line):
    return ('and',) + tuple(_prefix_goal(x, line) for x in goals)


# ---- infix / Prolog statements ----------------------------------------------------------------------------

class _Parser(object):
    """Recursive descent over one statement's tokens; records which syntax signals it used."""

    def __init__(self, toks, spell):
        self.t, self.i, self.signals, self.spell = toks, 0, {}, spell
        self.var_styles = {}

    def peek(self, k=0):
        return self.t[self.i + k][1] if self.i + k < len(self.t) else None

    def line(self):
        return self.t[min(self.i, len(self.t) - 1)][2]

    def take(self, want=None):
        if self.i >= len(self.t):
            raise SyntaxProblem('the statement on line %d ends early' % self.t[-1][2])
        kind, val, line = self.t[self.i]
        if want is not None and val != want:
            raise SyntaxProblem('expected %r, found %r on line %d' % (want, val, line))
        self.i += 1
        return kind, val, line

    def sig(self, name):
        self.signals.setdefault(name, self.line())

    @staticmethod
    def is_var(name):
        return name[0].isupper() or name[0] in '_?'

    def term(self):
        kind, val, line = self.take()
        if kind != 'name':
            raise SyntaxProblem('expected a name, found %r on line %d' % (val, line))
        if self.peek() == '(':
            if self.is_var(val):
                raise SyntaxProblem('a variable cannot take arguments (%r, line %d)' % (val, line))
            self.spell.setdefault(val.lower(), {}).setdefault(val, line)
            self.take('(')
            args = [self.term()]
            while self.peek() == ',':
                self.take(',')
                args.append(self.term())
            self.take(')')
            return (val,) + tuple(args)
        if self.is_var(val):
            return self.var(val, line)
        self.spell.setdefault(val.lower(), {}).setdefault(val, line)
        return val

    def var(self, name, line):
        style = '?x' if name[0] == '?' else 'X'
        self.var_styles.setdefault(style, line)
        if len(self.var_styles) > 1:
            raise SyntaxProblem('the statement on line %d writes variables both as ?x and as X' % line)
        if name[0] == '_':
            return ('?var', name)
        return '?' + name.lstrip('?').lower()

    def literal(self):
        nxt = self.peek()
        if nxt in ('~', '\\+') or (nxt == 'not' and self.peek(1) not in ('(', None, ',', '&', ')')):
            self.take()
            self.sig({'~': '~', '\\+': '\\+'}.get(nxt, 'not'))
            return ('not', self.literal())
        if nxt == '(':
            self.take('(')
            g = self.disjunction()
            self.take(')')
            return g
        t = self.term()
        if isinstance(t, tuple) and t[0] == 'not' and len(t) == 2:
            self.sig('not(')
            return ('not', t[1])
        if isinstance(t, tuple) and t[0] == 'or' and len(t) > 2:
            self.sig('or(')
            return ('or',) + t[1:]
        if self.peek() in ('=', '\\='):
            op = self.take()[1]
            other = self.term()
            return ('=', t, other) if op == '=' else ('distinct', t, other)
        return t

    def conjunction(self):
        goals = [self.literal()]
        while self.peek() in ('&', ','):
            self.sig(self.take()[1])
            goals.append(self.literal())
        return ('and',) + tuple(goals)

    def disjunction(self):
        branches = [self.conjunction()]
        while self.peek() in ('|', ';', 'or'):
            self.sig(self.take()[1])
            branches.append(self.conjunction())
        return branches[0] if len(branches) == 1 else ('or',) + tuple(branches)

    def statement(self):
        head = self.term()
        if self.peek() is None:
            return head
        op = self.take()[1]
        if op == ';':
            raise SyntaxProblem('";" after a statement with no body on line %d: in an infix or Prolog-style '
                                'statement ";" means "or"; write "%%" for a comment' % self.line())
        if op not in (':-', '<='):
            raise SyntaxProblem('expected ":-" or "<=" after the head, found %r on line %d' % (op, self.line()))
        self.sig(op)
        body = self.disjunction()
        if self.peek() is not None:
            raise SyntaxProblem('unexpected %r on line %d' % (self.peek(), self.line()))
        return ('<=', head, body)


_PROLOG_SIGNALS = (',', '\\+', 'not(', ';')
_INFIX_SIGNALS = ('&', '~', '|', '<=')


def _read(text):
    """(syntaxes used, forms)."""
    spell = {}
    used, forms = set(), []
    for kind, payload, line in _split(text):
        if kind == 'prefix':
            forms.append(_read_prefix(payload, line, spell))
            used.add(PREFIX)
            continue
        p = _Parser(payload, spell)
        forms.append(p.statement())
        pro = any(s in p.signals for s in _PROLOG_SIGNALS) or any(t[1].startswith('_') for t in payload)
        inf = any(s in p.signals for s in _INFIX_SIGNALS)
        if pro or inf:                       # a statement with neither (a fact, `h :- b`) fits both
            used.add(MIXED if pro and inf else PROLOG if pro else INFIX)
    if not used:
        used.add(INFIX)
    for low, spellings in spell.items():
        if len(spellings) > 1:
            (a, la), (b, lb) = sorted(spellings.items(), key=lambda kv: kv[1])[:2]
            raise SyntaxProblem('the name %r (line %d) is also written %r (line %d): one name must be spelled '
                                'the same way everywhere' % (a, la, b, lb))
    return used, forms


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
    names = {}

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
    """INFIX, PREFIX or PROLOG if every statement uses that syntax, else MIXED. Raises SyntaxProblem for
    text that cannot be read unambiguously."""
    used = _read(text)[0]
    return used.pop() if len(used) == 1 else MIXED


def to_canonical(text):
    """The canonical infix text (one statement per line) for a description in any accepted syntax."""
    from ggp.infix import forms_to_infix_lines
    return '\n'.join(forms_to_infix_lines(_expand(_read(text)[1]))) + '\n'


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
