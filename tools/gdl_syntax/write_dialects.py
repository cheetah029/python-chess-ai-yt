"""Write a game description, given in the official infix, in the other accepted syntaxes (#637).

Variants (each mechanical, from the parsed statements, in the same order):
- kif:        prefix KIF, lowercase, 0-arity names bare, `;` comments;
- kif_upper:  prefix KIF in capitals (`(<= (LEGAL ?P ...) (NOT ...))`), 0-arity names as `(TERMINAL)`;
- prolog:     `h :- b1, b2.` with `\\+`, `%` comments;
- prolog_not: `not(p)`, bodies over several lines, a `/* ... */` comment, tabs;
- infix_dots: infix with `.` ends, `<=` for `:-`, bodies broken after `&`, extra spaces and CRLF.

usage: python tools/gdl_syntax/write_dialects.py GAME_FILE OUT_DIR"""
import os
import sys

sys.path[:0] = ['.', 'src']
from ggp.infix import parse_infix  # noqa: E402

VARIANTS = ('kif', 'kif_upper', 'prolog', 'prolog_not', 'infix_dots')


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


def main(path, out_dir):
    forms = parse_infix(open(path).read())
    base = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(out_dir, exist_ok=True)
    for v in VARIANTS:
        with open(os.path.join(out_dir, '%s.%s.gdl' % (base, v)), 'w', newline='') as handle:
            handle.write(write(forms, v))


if __name__ == '__main__':
    main(*sys.argv[1:])
