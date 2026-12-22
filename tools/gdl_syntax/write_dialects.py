"""Write a game description, given in the official infix, in the other accepted syntaxes (#637).

Variants (each mechanical, from the parsed statements, in the same order):
- kif:        prefix KIF, lowercase, 0-arity names bare, `;` comments;
- kif_upper:  prefix KIF in capitals (`(<= (LEGAL ?P ...) (NOT ...))`), 0-arity names as `(TERMINAL)`;
- prolog:     `h :- b1, b2.` with `\\+`, `%` comments;
- prolog_not: `not(p)`, bodies over several lines, a `/* ... */` comment, tabs;
- infix_dots: infix with `.` ends, `<=` for `:-`, bodies broken after `&`, extra spaces and CRLF.

usage: python tools/gdl_syntax/write_dialects.py GAME_FILE OUT_DIR"""
import os
import random
import sys

sys.path[:0] = ['.', 'src']
from ggp.infix import parse_infix  # noqa: E402

VARIANTS = ('kif', 'kif_upper', 'prolog', 'prolog_not', 'infix_dots')
MIXED_SEEDS = (0, 1, 2, 3, 4)


def is_var(t):
    return isinstance(t, str) and t.startswith('?')


def infix_term(t):
    if isinstance(t, str):
        return t[1:].upper() if is_var(t) else t
    if len(t) == 1:
        return infix_term(t[0])
    return '%s(%s)' % (t[0], ','.join(infix_term(a) for a in t[1:]))


def kif_term(t, upper=False, paren0=False):
    if isinstance(t, str):
        return t.upper() if upper else t
    if len(t) == 1:
        name = t[0].upper() if upper else t[0]
        return '(%s)' % name if paren0 else name
    return '(%s)' % ' '.join(kif_term(a, upper, paren0) for a in t)


def split(form):
    if isinstance(form, tuple) and form and form[0] == '<=':
        return form[1], list(form[2:])
    return form, []


def write(forms, variant):
    lines = []
    if variant == 'kif':
        lines.append('; written mechanically from the official infix file (#637)')
        for f in forms:
            h, b = split(f)
            if isinstance(f, tuple) and f and f[0] == '<=':
                lines.append('(<= %s%s)' % (kif_term(h), ''.join(' ' + kif_term(x) for x in b)))
            else:
                lines.append(kif_term(h))
    elif variant == 'kif_upper':
        lines.append('; WRITTEN IN CAPITALS: KIF IS CASE-INSENSITIVE')
        for f in forms:
            h, b = split(f)
            if isinstance(f, tuple) and f and f[0] == '<=':
                body = '\n    '.join(kif_term(x, True, True) for x in b)
                lines.append('(<= %s\n    %s)' % (kif_term(h, True, True), body) if b else
                             '(<= %s)' % kif_term(h, True, True))
            else:
                lines.append(kif_term(h, True, True))
    elif variant in ('prolog', 'prolog_not'):
        lines.append('% written mechanically from the official infix file (#637)' if variant == 'prolog' else
                     '/* written mechanically\n   from the official infix file (#637) */')

        def lit(x):
            if isinstance(x, tuple) and x[0] == 'not':
                if variant == 'prolog_not':
                    return 'not(%s)' % infix_term(x[1])
                return '\\+ ' + infix_term(x[1])
            return infix_term(x)
        for f in forms:
            h, b = split(f)
            if b:
                sep = ', ' if variant == 'prolog' else ',\n\t'
                lines.append('%s :- %s.' % (infix_term(h), sep.join(lit(x) for x in b)))
            else:
                lines.append('%s.' % infix_term(h))
    elif variant == 'infix_dots':
        lines.append('%  written mechanically from the official infix file (#637)')
        for f in forms:
            h, b = split(f)
            def lit(x):
                return '~' + infix_term(x[1]) if isinstance(x, tuple) and x[0] == 'not' else infix_term(x)
            if b:
                lines.append('%s   <=   %s .' % (infix_term(h), ' &\r\n        '.join(lit(x) for x in b)))
            else:
                lines.append('  %s.' % infix_term(h))
    else:
        raise ValueError(variant)
    newline = '\r\n' if variant == 'infix_dots' else '\n'
    return newline.join(lines) + newline


def text_term(t, qvars):
    if isinstance(t, str):
        if is_var(t):
            return t if qvars else t[1:].upper()
        return t
    if len(t) == 1:
        return text_term(t[0], qvars)
    return '%s(%s)' % (t[0], ','.join(text_term(a, qvars) for a in t[1:]))


def write_mixed(forms, seed):
    """A random syntax per statement (lowercase KIF, or infix/Prolog with random operators), plus random
    comments, periods, line breaks and spacing. Only lowercase names, so no name gets two spellings."""
    rng = random.Random(seed)
    out = ['%% mixed syntax, seed %d (#637)' % seed]
    prev = None                        # 'dot', 'prefix' or 'open' (a text statement ended by a line end)
    i = 0
    while i < len(forms):
        f = forms[i]
        i += 1
        h, b = split(f)
        merge = None
        if b and i < len(forms) and rng.random() < 0.5:
            h2, b2 = split(forms[i])
            if h2 == h and b2 and isinstance(forms[i], tuple) and forms[i][0] == '<=':
                merge = b2                 # two rules with one head: written as one rule with "or"
                i += 1
        r = rng.random()
        if r < 0.15:
            out.append(rng.choice(['% a comment', '/* a block comment */']))
        elif r < 0.25 and prev in ('dot', 'prefix'):
            out.append('; a KIF-style comment')
        elif r < 0.3:
            out.append('')
            if rng.random() < 0.5:
                out.append('; a comment after a blank line')
        kind = rng.choice(['kif', 'text', 'text'])
        if kind == 'kif' and merge is not None:
            conj = lambda bb: '(and %s)' % ' '.join(kif_term(x) for x in bb) if len(bb) > 1 else kif_term(bb[0])
            out.append('(<= %s (or %s %s))' % (kif_term(h), conj(b), conj(merge)))
            prev = 'prefix'
            continue
        if kind == 'kif':
            if isinstance(f, tuple) and f and f[0] == '<=':
                out.append('(<= %s%s)%s' % (kif_term(h, False, rng.random() < 0.5),
                                            ''.join(' ' + kif_term(x, False, rng.random() < 0.5) for x in b),
                                            rng.choice(['', ' ; trailing comment', '.'])))
            else:
                out.append(kif_term(h, False, rng.random() < 0.5))
            prev = 'prefix'
            continue
        qv = rng.random() < 0.3

        def lit(x):
            if isinstance(x, tuple) and x[0] == 'not':
                inner = text_term(x[1], qv)
                return rng.choice(['~' + inner, '\\+ ' + inner, 'not ' + inner, 'not(%s)' % inner])
            return text_term(x, qv)
        dot = rng.random() < 0.5

        def body(bb):
            parts = [lit(bb[0])]
            for x in bb[1:]:
                op = rng.choice([' & ', ', ', ' &\n    ', ',\n\t'])
                parts.append(op + lit(x))
            return ''.join(parts)
        if merge is not None:
            line = '%s %s (%s)%s(%s)' % (text_term(h, qv), rng.choice([':-', '<=']), body(b),
                                         rng.choice([' | ', ' ; ', ' or ', ' |\n    ']), body(merge))
        elif b:
            line = '%s %s %s' % (text_term(h, qv), rng.choice([':-', '<=']), body(b))
        else:
            line = text_term(h, qv)
        out.append(line + ('.' if dot else '') + rng.choice(['', '  % note']))
        prev = 'dot' if dot else 'open'
    return '\n'.join(out) + '\n'


def write_mixed_within(forms, seed):
    """Syntax mixed WITHIN statements (#637, user follow-up): every literal and term written at random as
    an infix term or a prefix list, every variable at random as X or ?x (one spelling per variable per
    statement), negation and "and" at random; prefix statements holding infix-style terms (only ?x
    variables there); prefix heads with infix bodies. Lowercase names only."""
    rng = random.Random(1000 + seed)
    out = ['%% syntax mixed within statements, seed %d (#637)' % seed]

    def var_style(f):
        styles = {}

        def walk(t):
            if isinstance(t, tuple):
                for x in t:
                    walk(x)
            elif is_var(t):
                styles.setdefault(t, rng.choice(['X', '?x']))
        walk(f)
        return styles

    for f in forms:
        h, b = split(f)
        rule = isinstance(f, tuple) and f and f[0] == '<='
        prefix_stmt = rng.random() < 0.3
        styles = var_style(f)

        def v(t, in_prefix):
            if in_prefix or styles[t] == '?x':
                return t
            return t[1:].upper()

        def term(t, in_prefix, kif_ok=True):
            """A term: a name, a variable, an infix call f(a,b) or a prefix list (f a b)."""
            if isinstance(t, str):
                return v(t, in_prefix) if is_var(t) else t
            if len(t) == 1:
                return t[0]
            if kif_ok and rng.random() < 0.5:
                return '(%s)' % ' '.join([t[0]] + [term(a, in_prefix) for a in t[1:]])
            return '%s(%s)' % (t[0], ','.join(term(a, in_prefix, kif_ok) for a in t[1:]))

        def kif_lit(x, in_prefix):
            if isinstance(x, tuple) and x[0] == 'not':
                return '(not %s)' % kif_lit(x[1], in_prefix)
            if isinstance(x, tuple) and len(x) > 1:
                if rng.random() < 0.3:                   # an infix-style call as the list's item
                    return '%s(%s)' % (x[0], ','.join(term(a, in_prefix) for a in x[1:]))
                return '(%s)' % ' '.join([x[0]] + [term(a, in_prefix) for a in x[1:]])
            return x if isinstance(x, str) else x[0]

        def text_lit(x):
            if isinstance(x, tuple) and x[0] == 'not':
                if rng.random() < 0.3:
                    return '(not %s)' % kif_lit(x[1], False)
                inner = text_lit(x[1])
                return rng.choice(['~' + inner, '\\+ ' + inner, 'not ' + inner])
            if isinstance(x, tuple) and len(x) > 1 and rng.random() < 0.4:
                return kif_lit(x, False)
            return term(x, False, kif_ok=False) if rng.random() < 0.5 else term(x, False)

        if prefix_stmt:
            if rule:
                out.append('(<= %s%s)' % (kif_lit(h, True), ''.join(' ' + kif_lit(x, True) for x in b)))
            else:
                out.append(kif_lit(h, True) if isinstance(h, tuple) and len(h) > 1 else '(%s)' % kif_lit(h, True))
            continue
        if rule and b and isinstance(h, tuple) and len(h) > 1 and rng.random() < 0.2:
            head = '(%s)' % ' '.join([h[0]] + [term(a, False) for a in h[1:]])   # a prefix head
        else:
            head = term(h, False, kif_ok=False)
        if b:
            parts = [text_lit(b[0])]
            for x in b[1:]:
                parts.append(rng.choice([' & ', ', ', ' &\n    ']) + text_lit(x))
            out.append('%s %s %s.' % (head, rng.choice([':-', '<=']), ''.join(parts)))
        else:
            out.append(head + '.')
    return '\n'.join(out) + '\n'


def main(path, out_dir):
    forms = parse_infix(open(path).read())
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(out_dir, exist_ok=True)
    for v in VARIANTS:
        with open(os.path.join(out_dir, '%s.%s.gdl' % (base, v)), 'w', newline='') as handle:
            handle.write(write(forms, v))
    for seed in MIXED_SEEDS:
        with open(os.path.join(out_dir, '%s.mixed%d.gdl' % (base, seed)), 'w') as handle:
            handle.write(write_mixed(forms, seed))
        with open(os.path.join(out_dir, '%s.within%d.gdl' % (base, seed)), 'w') as handle:
            handle.write(write_mixed_within(forms, seed))


if __name__ == '__main__':
    main(*sys.argv[1:])
