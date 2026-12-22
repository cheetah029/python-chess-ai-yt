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
nothing there. (Two KIF spellings that differ only by case are the same name by KIF's own
definition, so they are folded together, not refused.)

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

## 7. Proposed new wording for CLAUDE.md's "GDL dialect" section (for the coordinator; not edited here)

Replace the bullet "**The LGREF framework takes infix as input.** `lgref.identify.load` refuses a
prefix file with a message naming the converter." with:

> - **The project's own files are infix.** `lgref.identify.load` reads the official infix form
>   only and refuses prefix, as before.
> - **LGREF also accepts other GDL syntaxes as input** through `lgref.gdl_syntax.load` (#637):
>   prefix KIF, Prolog style and infix variants (periods, `<=`, `|`, several lines).
>   **Mixed syntax is accepted per statement**: a statement starting with `(` is prefix, any other
>   is infix or Prolog style with mixed operators. `lgref.gdl_syntax` turns the text into the
>   canonical infix and loads it through the same path, so the statements and the grouping are
>   identical (tested on every dev game, single-syntax and randomly mixed). Truly ambiguous text
>   (a `;` that could be a comment or "or", one name in two spellings) is refused with the line
>   and the reason. This is for reading other people's descriptions; the project's own files,
>   documents and explanations still use infix only.

## 8. Results (2026-12-21)

- Every dev game in the five mechanical variants (KIF, KIF in capitals, Prolog with `\+`, Prolog
  with `not(...)` over several lines, infix with periods, `<=`, CRLF and broken lines): statements
  identical to the official file (90 of 90), and the 12j grouping identical (90 of 90). The 12k
  grouping (PR #635 at 82a5f19, stacked in a scratch clone) is identical too (96 of 96, hand files
  included).
- Hand-written: nim in KIF (with `(or (and ...))`), Prolog (with `;`) and infix (with `|`);
  tictactoe in Prolog (with `;` and `\=`); montyhall (GDL-II) in mixed-case KIF and in Prolog:
  statements and groupings identical (6 of 6).
- Tests: `lgref/tests/test_gdl_syntax.py`, 142 cases (each syntax element, detection, every
  refusal, every game × variant, every hand file).
- Mutation checks, each caught:

  | mutation | tests failing |
  |---|---|
  | negation read as positive | 45 |
  | `or` branches in reverse order | 12 |
  | KIF not folded to lowercase | 21 |
  | conjuncts in reverse order | 109 |
  | the mixed-syntax refusal removed | 3 |

## 9. Mixed syntax per statement (user request and coordinator decisions, 2026-12-21)

The user asked for files that mix syntaxes to work. The coordinator settled the rules.
- **Per statement.** A statement starting with `(` is prefix; any other is infix or Prolog style,
  with mixed operators allowed (`:-`/`<=`, `&`/`,`, `~`/`not`/`\+`, `|`/`;`/`or`).
- **Variables.** `?x` or uppercase, one convention per statement; `_` names are variables.
- **`;` by place.** Inside an infix/Prolog statement, between literals or inside brackets, it is
  "or". At the start of a line, after a complete prefix statement, or inside a prefix statement,
  it is a comment. Refused: a line starting with `;` directly after a line that ended an
  infix/Prolog statement without `.`. A blank line in between makes it a comment.
- **Spelling.** Names are folded to lowercase only in prefix statements. A name spelled two ways
  that differ only by case is refused, prefix statements included. This replaces the earlier
  fold-together choice of section 2, so the hand-written montyhall KIF now spells each name one way.
- **Detection.** `detect()` returns `mixed` when statements use different syntaxes. Statements
  with no telling operator (facts, `h :- b`) fit both infix and Prolog and do not count.

**Proof.**
- `write_dialects.write_mixed` gives each statement a random syntax (lowercase KIF, infix or
  Prolog) and random operators, comments, periods and line breaks. It also writes pairs of rules
  with one head as one rule with "or". 5 seeds per dev game, 90 files.
- All 186 files (90 mixed, 90 single-syntax, 6 hand-written) load to the official statements and
  give the official grouping, for 12j and for 12k (186 of 186 each; 12k from PR #635 stacked in a
  scratch clone).

Tests: 245 passed. Mutations, each caught:

| mutation | tests failing |
|---|---|
| negation dropped | 125 |
| "or" reversed | 98 |
| prefix not folded | 21 |
| conjuncts reversed | 205 |
| spelling check off | 2 |
| `;` ambiguity check off | 1 |
| line-start `;` read as "or" | 133 |
| variable-style check off | 1 |
| line-continuation lookahead off | 2 |

## 10. Syntax mixed within a statement (user follow-up and coordinator decisions, 2026-12-21)

The user asked: "What if a statement itself mixes some syntax but is still unambiguous? Should that
be accepted as well?" The coordinator's answer was yes, with these rules.

- **Two variable styles are two variables.** `X` becomes `?x`. A `?x` whose name an uppercase
  variable of the same statement already uses gets a fresh name, so `P` and `?p` stay apart. This
  reverses section 9's "one convention per statement".
  - Refused: two uppercase variables that differ only by case (`Pile`, `PILE`), which the canonical
    form would merge.
- **Prefix pieces in infix/Prolog statements.**
  - A bracket in a literal or argument place that holds space-separated items and no infix
    operator is a prefix literal or term: `(true (control P))`, `(does ?p (mark M))`.
  - A bracket with one item, or with operators only between items, is grouping: `(a)`,
    `(a & b)`, `(not p)`.
  - Refused: a bracket holding both, e.g. `(a b & c)`.
  - A list's first item is a predicate or function name, even in capitals.
  - Uppercase items after it are the statement's variables, as in infix.
  - Names inside prefix pieces are folded to lowercase; two spellings of one name are still
    refused.
- **Infix-style terms in prefix statements.** `(<= (legal ?p noop) true(control(?p)))`
  - Refused: an uppercase name inside such a term (variable as in infix, or constant as in KIF?).
- **A prefix head with an infix body.** `(legal ?p noop) :- true(control(?p))` is read as one
  infix statement.

**Proof.**
- `write_dialects.write_mixed_within` (5 seeds per dev game, 90 files) writes each literal and term
  at random as an infix term or a prefix list, and each variable at random as `X` or `?x` (one
  spelling per variable per statement). It uses every negation form, prefix statements holding
  infix terms, and prefix heads with infix bodies.
- All 90 load to the official statements, as do the 186 earlier files (276 in all).
- Groupings: all 276 files give the official 12j grouping (276 of 276) and, with PR #635 stacked in a scratch clone, the official 12k grouping (276 of 276).
- Tests: 351 passed.

Mutations, each caught:

| mutation | tests failing |
|---|---|
| prefix pieces never recognised | 96 |
| ambiguous-bracket refusal off | 1 |
| `?p` merged with `P` | 1 |
| uppercase in a prefix statement's infix term not refused | 1 |
| case-only variable clash not refused | 1 |
| prefix head with infix body not read | 88 |
| prefix pieces not folded | 21 |
| negation dropped | 209 |
| "or" order reversed | 100 |
| spelling check off | 3 |
| `;` ambiguity check off | 1 |
| conjunct order reversed | 300 |
