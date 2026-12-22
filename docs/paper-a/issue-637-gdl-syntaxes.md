# Issue #637: LGREF accepts GDL in several syntaxes. Plan, written before any code (2026-12-21)

**Request (user, 2026-12-21):** LGREF must read game descriptions written in different GDL
syntaxes (for example `&`, `~`, `not`, `:-`, `<=`, commas, periods) and give identical groupings.
Ludii comes later.

**What stays unchanged:**
- the V2.3 grouping code (`lgref/identify`, frozen);
- `lgref.identify.load`, which reads the official infix file and refuses prefix;
- the official dialect of this project's own files: infix HRF.

## 1. Design

A separate input layer, `lgref/gdl_syntax.py`, outside `lgref/identify`.
- `detect(text)` names the dialect, or refuses with an error that names the problem.
- `to_canonical(text)` returns the canonical infix text that `ggp.infix.parse_infix` reads.
- `load(path_or_text)` returns the normalised statements, as `lgref.identify.load` would for the
  canonical text.

Every dialect is read into the same internal forms (the prefix tuples `ggp` already uses), then
written out by the existing `ggp.infix.forms_to_infix_lines`. That function is the one
`build_integrated.py` uses, so it expands `or` and resolves `=` the same way. The canonical text then
goes through the unchanged `parse_infix` and `normalize`. So there is exactly one path into the
grouping code, and it is today's.

## 2. The dialects and every syntax element

| element | infix HRF (official) | prefix KIF | Prolog style | internal form |
|---|---|---|---|---|
| rule | `h :- b1 & b2` | `(<= h b1 b2)` | `h :- b1, b2.` | `('<=', h, b1, b2)` |
| fact | `role(white)` | `(role white)` | `role(white).` | `('role', 'white')` |
| 0-arity name | `terminal` | `terminal` or `(terminal)` | `terminal.` | `('terminal',)` (in predicate places) |
| conjunction | `&` | separate body items | `,` at the top of the body | body list |
| negation | `~p` | `(not p)` | `\+ p`, `\+p`, `not(p)` | `('not', p)` |
| disjunction | `a \| b` (see Q2) | `(or a b)` | `( a ; b )` | `('or', a, b)`, expanded to one rule per branch |
| distinct | `distinct(X,Y)` | `(distinct ?x ?y)` | `distinct(X,Y)`, `X \= Y` (see Q3) | `('distinct', x, y)` |
| equality | – | `(= ?x c)` | `X = c` (see Q3) | `('=', x, c)`, resolved by substitution, as today |
| variable | `X`, `Pile` (uppercase first) | `?x` | `X`, `_X`, `_` | `'?x'` (lowercase) |
| constant | `white`, `0`, `a_b` | `white` (any case) | `white`, `0` | the lowercase name |
| comment | `%` to end of line | `;` to end of line | `%` to end of line, `/* … */` | dropped |
| statement end | end of line; an optional `.` | the closing parenthesis | `.` (required) | – |
| keywords | role, init, true, does, legal, next, terminal, goal, distinct; GDL-II `sees`, `random`; GDL-III `knows` | the same names, any case | the same names | unchanged names |

**Case.** KIF is case-insensitive in the GGP literature (`(ROLE white)` = `(role white)`), so KIF
text is folded to lowercase. In infix and Prolog style, case decides variable against constant, so
constants keep their spelling. No dev game has a mixed-case constant (checked), so folding loses
nothing there; a KIF file whose constants differ only by case is refused.

**Variables.** All variables become lowercase internal names, as `parse_infix` already does (`FF`
→ `?ff`).
- Prolog's `_` (anonymous) becomes a fresh name per occurrence.
- `_X` becomes a name that cannot clash with the statement's other variables.
- Infix output needs an uppercase first letter, so such names are given one (`_X` → `UX…`). Names
  never cross statements, so only the shape of the statement matters.
- Two infix or Prolog variables that differ only by case (`X` and `x`) cannot happen, because `x`
  is a constant there.

**Statements over several lines.** Infix and Prolog statements may span lines: a statement ends at
a `.` at bracket depth 0, or at a line end at bracket depth 0 when the line does not end in an
operator (`:-`, `&`, `,`, `|`, `;`). A `.` anywhere else (inside a name, after an operator) is
refused.

**Whitespace.** Spaces, tabs and blank lines anywhere between tokens; CRLF line ends.

## 3. Detection (unambiguous or refused)

Signals, read after comments are removed:
- **KIF:** the first statement starts with `(`, and `(<=` or a top-level parenthesised form
  appears. Any `:-` or a top-level `name(` term alongside it means **mixed: refused**.
- **Infix HRF:** `:-` rules joined by `&` and negated by `~`.
- **Prolog style:** `:-` rules joined by top-level `,`, negated by `\+` or `not(`, every statement
  ending in `.`.

Refused, each with a message naming the two signals and a line number:
- `&` and a top-level `,` both used as "and";
- `~` and `\+` or `not(` both used as "not";
- `|` and `;` both used as "or";
- prefix parentheses mixed with `:-`;
- some statements ending in `.` and others not, in a file with multi-line statements.

**Text that fits two dialects at once** (only facts, or only one-literal bodies): infix and Prolog
style then read it the same way, statement for statement, so it is accepted as infix. That is not
an ambiguity of meaning, and a test checks that both readings give the same statements.

## 4. Proof

1. **Mechanical converters**, `tools/gdl_syntax/write_dialects.py`: from each official infix file,
   write the same description in KIF (lowercase and uppercase keyword variants), in Prolog style
   (with `\+` and with `not(...)`), and in infix with periods, odd whitespace and multi-line
   bodies.
2. **By hand:** nim, tictactoe and montyhall written by hand in each dialect (not by the
   converter), including `or` / `;` / `|` bodies that the infix file spells out as several rules.
3. **For all 18 dev games and every dialect variant:**
   - the loaded statements equal the official file's: same order, same internal forms, same node
     ids;
   - the V2.3 groupings (`lgref_v23_c3f12j`, and 12k from #634 / PR #635 if it is merged first)
     equal the official file's at seed 0.
   Groupings are a heavy job (homestead takes minutes), so they run through memguard, once per
   dialect.
4. **Hand-built tests per syntax element** (each row of the table), each detection signal, each
   refusal, and mutation checks: break one mapping (for example `\+` read as positive, or `or`
   branches in reverse order) and confirm a test fails.

## 5. Docs

- A short "Accepted input" section in `lgref/README.md`.
- Proposed new wording for CLAUDE.md's "GDL dialect" section, sent to the coordinator (not
  edited here). It keeps infix as the official form of the project's own files and says the input
  layer reads the other dialects.

## 6. Questions for the coordinator / user

- **Q1.** Should `lgref.identify.load` itself route through the new layer, or stay as is
  (refusing prefix), with a new entry point `lgref.gdl_syntax.load`? **Proposed:** a new entry
  point, so the frozen path and every recorded number stay untouched.
- **Q2.** Infix disjunction: Stanford's HRF material rarely writes `|`; this project's files never
  do. **Proposed:** accept `|` in bodies, expanded like KIF `or`.
- **Q3.** Prolog equality and inequality (`X = c`, `X \= Y`): **proposed** `=` as KIF's `=`
  (resolved by substitution, as `build_integrated.py` does), `\=` as `distinct`.
- **Q4.** An infix rule written `h <= b1 & b2` (some HRF variants): **proposed** accepted as `:-`.
  KIF stays the only dialect where `<=` comes first.
- **Q5.** Quoted atoms (`'White'`) and Prolog operators other than the above: **proposed**
  refused with a clear message.
