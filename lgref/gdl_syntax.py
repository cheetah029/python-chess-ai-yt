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
            if text.startswith(':-', k) or text.startswith('<=', k):
                line = start                   # a prefix head with an infix body: read as one text statement
                c = None
            else:
                if k < n and text[k] == '.':
                    j = k + 1
                out.append(('prefix', ''.join(buf), start))
                last_text_open_end = None
                i = j
                continue
        toks, start, depth, ended_by_dot, sp = [], line, 0, False, True
        while i < n:
            if text[i] == '\n':
                sp = True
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
                sp = True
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
            toks.append((kind, val, line, sp))
            sp = False
        if depth != 0:
            raise SyntaxProblem('the statement starting on line %d has unbalanced brackets' % start)
        if not toks:
            if ended_by_dot:
                raise SyntaxProblem('a "." with no statement before it on line %d' % line)
            continue
        out.append(('text', toks, start))
        last_text_open_end = None if ended_by_dot else line
    return out


# ---- reading statements (prefix, infix and Prolog style, mixed within one statement) ----------------------

_BINARY = {',', '&', '|', ';', '=', '\\=', ':-', '<='}
_UNARY = {'~', '\\+'}
_KEYWORD_OPS = {'or', 'and'}


def _payload_tokens(payload, line):
    """Tokens (kind, value, line, preceded by whitespace) of a prefix statement's text."""
    out, sp = [], True
    for m in _TOKEN.finditer(payload):
        kind, val = m.lastgroup, m.group(0)
        if kind == 'ws':
            sp = True
            continue
        if val == '\n' or kind == 'bad' and val == '\n':
            line += 1
            sp = True
            continue
        if kind == 'quote':
            raise SyntaxProblem('quoted names are not GDL (line %d)' % line)
        if kind == 'bad':
            raise SyntaxProblem('unexpected character %r on line %d' % (val, line))
        out.append((kind, val, line, sp))
        sp = False
    return out


class _Parser(object):
    """One statement. `mode` 'text' (infix or Prolog style, possibly holding prefix pieces) or 'prefix' (a
    prefix statement, possibly holding infix-style terms). Records the syntax signals it used."""

    def __init__(self, toks, mode, spell):
        self.t, self.i, self.mode, self.spell = toks, 0, mode, spell
        self.signals = {}

    # -- tokens
    def peek(self, k=0):
        return self.t[self.i + k][1] if self.i + k < len(self.t) else None

    def tok(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else None

    def line(self):
        return self.t[min(self.i, len(self.t) - 1)][2]

    def take(self, want=None):
        if self.i >= len(self.t):
            raise SyntaxProblem('the statement on line %d ends early' % self.t[-1][2])
        tok = self.t[self.i]
        if want is not None and tok[1] != want:
            raise SyntaxProblem('expected %r, found %r on line %d' % (want, tok[1], tok[2]))
        self.i += 1
        return tok

    def sig(self, name):
        self.signals.setdefault(name, self.line())

    def call_follows(self):
        """The current token is a name immediately followed (no space) by '(': an infix-style term."""
        a, b = self.tok(), self.tok(1)
        return a is not None and a[0] == 'name' and b is not None and b[1] == '(' and not b[3]

    # -- names
    def name(self, val, line, kif):
        """A constant or predicate name; folded to lowercase in prefix pieces. Every spelling is recorded."""
        self.spell.setdefault(val.lower(), {}).setdefault(val, line)
        return val.lower() if kif else val

    def atom(self, kif, in_prefix_statement):
        """A name or variable token as a term."""
        kind, val, line, _sp = self.take()
        if kind != 'name':
            raise SyntaxProblem('expected a name, found %r on line %d' % (val, line))
        if val[0] == '?':
            return ('?var', 'q', val[1:], line)
        if val[0] == '_':
            return ('?var', 'u', val, line)
        if val[0].isupper():
            if in_prefix_statement and not kif:
                raise SyntaxProblem('%r on line %d is inside an infix-style term in a prefix statement: it '
                                    'could be a variable (infix) or a constant (prefix). Write ?%s for a '
                                    'variable or %s for a constant' % (val, line, val.lower(), val.lower()))
            if in_prefix_statement or (kif and self.mode == 'prefix'):
                return self.name(val, line, True)
            return ('?var', 'x', val, line)
        return self.name(val, line, kif)

    # -- infix-style terms
    def infix_term(self):
        if self.peek() == '(':
            return self.kif_term(self.kif_list())
        if self.call_follows():
            kind, val, line, _sp = self.take()
            if val[0].isupper() or val[0] in '?_':
                raise SyntaxProblem('a variable cannot take arguments (%r, line %d)' % (val, line))
            head = self.name(val, line, False)
            self.take('(')
            args = [self.infix_term()]
            while self.peek() == ',':
                self.take(',')
                args.append(self.infix_term())
            self.take(')')
            return (head,) + tuple(args)
        return self.atom(False, self.mode == 'prefix')

    # -- prefix lists
    def kif_list(self):
        """'(' item* ')' -> ('list', [items], line); an item is an atom, an infix-style call or a list."""
        line = self.take('(')[2]
        items = []
        while self.peek() != ')':
            if self.peek() is None:
                raise SyntaxProblem('unbalanced brackets in the statement on line %d' % line)
            if self.peek() == '(':
                items.append(self.kif_list())
            elif self.call_follows():
                items.append(('term', self.infix_term()))
            elif self.tok()[0] == 'name' and not items and self.peek()[0].isupper():
                kind, val, ln, _sp = self.take()       # a list's first item names a predicate or function
                items.append(('term', self.name(val, ln, True)))
            elif self.tok()[0] == 'name':
                items.append(('term', self.atom(True, False)))
            elif not items and self.peek() in ('<=', '='):
                items.append(('term', self.take()[1]))
            else:
                raise SyntaxProblem('%r inside a prefix list on line %d: a prefix list holds names, '
                                    'variables and lists only' % (self.peek(), self.tok()[2]))
        self.take(')')
        self.sig('prefix')
        return ('list', items, line)

    def kif_term(self, item):
        if item[0] == 'term':
            return item[1]
        _l, items, line = item
        if not items:
            raise SyntaxProblem('an empty list "()" on line %d' % line)
        head = items[0]
        if head[0] != 'term' or not isinstance(head[1], str):
            raise SyntaxProblem('a prefix list must start with a name (line %d)' % line)
        return (head[1],) + tuple(self.kif_term(x) for x in items[1:])

    def kif_literal(self, item):
        if item[0] == 'term':
            return item[1]
        _l, items, line = item
        head = items[0][1] if items and items[0][0] == 'term' else None
        if head == 'not':
            if len(items) != 2:
                raise SyntaxProblem('(not ...) takes one argument (line %d)' % line)
            return ('not', self.kif_literal(items[1]))
        if head == 'or':
            return ('or',) + tuple(self.kif_literal(x) for x in items[1:])
        if head == 'and':
            return ('and',) + tuple(self.kif_literal(x) for x in items[1:])
        return self.kif_term(item)

    # -- deciding what a bracket in an infix body is
    def group_kind(self):
        """'kif' (a prefix literal: whitespace-separated items, no infix operator) or 'group' (infix
        grouping). Refuses a bracket that holds both juxtaposed items and infix operators."""
        line = self.tok()[2]
        j, depth, items, ops, prev_item = self.i + 1, 0, 0, [], False
        juxtaposed = False
        while j < len(self.t):
            kind, val, _l, sp = self.t[j]
            if depth == 0 and val == ')':
                break
            if val == '(':
                if depth == 0 and not (j > 0 and self.t[j - 1][0] == 'name' and not sp):
                    if prev_item:
                        juxtaposed = True
                    items += 1
                    prev_item = True
                depth += 1
            elif val == ')':
                depth -= 1
            elif depth == 0:
                if kind == 'name' and not (val in _KEYWORD_OPS and items > 0):
                    if prev_item and not (j > 0 and self.t[j - 1][1] in ('not',)):
                        juxtaposed = True
                    items += 1
                    prev_item = True
                elif val in _BINARY or val in _KEYWORD_OPS:
                    ops.append(val)
                    prev_item = False
                elif val in _UNARY:
                    ops.append(val)
                    prev_item = False
            j += 1
        if juxtaposed and ops:
            raise SyntaxProblem('the bracket on line %d holds both space-separated terms (prefix style) and '
                                '%r (infix style), so it could be read either way' % (line, ops[0]))
        return 'kif' if juxtaposed else 'group'

    # -- infix / Prolog bodies
    def literal(self):
        nxt = self.peek()
        if nxt in _UNARY or (nxt == 'not' and not self.call_follows() and self.peek(1) not in
                             (None, ',', '&', ')', '|', ';')):
            self.take()
            self.sig({'~': '~', '\\+': '\\+'}.get(nxt, 'not'))
            return ('not', self.literal())
        if nxt == '(':
            if self.group_kind() == 'kif':
                return self.kif_literal(self.kif_list())
            self.take('(')
            g = self.disjunction()
            self.take(')')
            return g
        t = self.infix_term()
        if isinstance(t, tuple) and t[0] == 'not' and len(t) == 2:
            self.sig('not(')
            return ('not', t[1])
        if isinstance(t, tuple) and t[0] == 'or' and len(t) > 2:
            self.sig('or(')
            return ('or',) + t[1:]
        if self.peek() in ('=', '\\='):
            op = self.take()[1]
            other = self.infix_term()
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

    def head(self):
        if self.peek() == '(':
            return self.kif_term(self.kif_list())
        return self.infix_term()

    def statement(self):
        if self.mode == 'prefix':
            item = self.kif_list()
            if self.peek() is not None:
                raise SyntaxProblem('unexpected %r after the prefix statement on line %d'
                                    % (self.peek(), self.line()))
            items = item[1]
            if items and items[0] == ('term', '<='):
                if len(items) < 2:
                    raise SyntaxProblem('(<= ...) with no head on line %d' % item[2])
                return ('<=', self.kif_term(items[1]), ('and',) + tuple(self.kif_literal(x) for x in items[2:]))
            return self.kif_term(item)
        head = self.head()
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
            p = _Parser(_payload_tokens(payload, line), 'prefix', spell)
            forms.append(_resolve_vars(p.statement(), line))
            used.add(PREFIX)
            continue
        p = _Parser(payload, 'text', spell)
        forms.append(_resolve_vars(p.statement(), line))
        pro = any(s in p.signals for s in _PROLOG_SIGNALS)
        inf = any(s in p.signals for s in _INFIX_SIGNALS)
        kif = 'prefix' in p.signals
        tags = {t for t, on in ((PROLOG, pro), (INFIX, inf), (PREFIX, kif)) if on}
        if tags:
            used.add(tags.pop() if len(tags) == 1 else MIXED)
    if not used:
        used.add(INFIX)
    for low, spellings in spell.items():
        if len(spellings) > 1:
            (a, la), (b, lb) = sorted(spellings.items(), key=lambda kv: kv[1])[:2]
            raise SyntaxProblem('the name %r (line %d) is also written %r (line %d): one name must be spelled '
                                'the same way everywhere' % (a, la, b, lb))
    return used, forms


def _resolve_vars(form, line):
    """Turn the statement's variable placeholders into internal names ('?x').
    - 'x' (an uppercase name, as in infix): '?' + the name in lowercase; two such names that differ only
      by case (Pile, PILE) would become one variable, so they are refused;
    - 'q' (a ?x name, as in prefix): '?' + the name in lowercase (prefix is case-insensitive); if that is
      already an uppercase variable's name, a fresh name, because ?p and P are different variables;
    - 'u' (an underscore name): a fresh name; '_' alone is a new variable at every place."""
    found = {'x': {}, 'q': {}, 'u': set()}

    def walk(t):
        if isinstance(t, tuple):
            if t[:1] == ('?var',):
                if t[1] == 'u':
                    found['u'].add(t[2])
                else:
                    found[t[1]].setdefault(t[2].lower(), set()).add(t[2])
                return
            for x in t:
                walk(x)
    walk(form)
    for low, spellings in found['x'].items():
        if len(spellings) > 1:
            a, b = sorted(spellings)[:2]
            raise SyntaxProblem('the statement on line %d has variables %r and %r, which differ only by case: '
                                'they would become one variable' % (line, a, b))
    taken = {'?' + low for low in found['x']}
    names = {}

    def fresh(base):
        k = 1
        while '?%s%d' % (base, k) in taken:
            k += 1
        taken.add('?%s%d' % (base, k))
        return '?%s%d' % (base, k)
    for low in sorted(found['q']):
        names[('q', low)] = '?' + low if '?' + low not in taken else fresh(low + 'q')
        taken.add(names[('q', low)])

    def sub(t):
        if isinstance(t, tuple):
            if t[:1] == ('?var',):
                style, name = t[1], t[2]
                if style == 'x':
                    return '?' + name.lower()
                if style == 'q':
                    return names[('q', name.lower())]
                if name == '_':
                    return fresh('anon')
                if ('u', name) not in names:
                    names[('u', name)] = fresh('u' + re.sub(r'[^a-z0-9]', '', name.lower()) + 'v')
                return names[('u', name)]
            return tuple(sub(x) for x in t)
        return t
    return sub(form)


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


def _expand(forms):
    out = []
    for f in forms:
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
