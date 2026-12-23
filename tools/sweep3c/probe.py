"""Reach probe (#645 extra screen): a variant whose groups equal 12k's may simply never execute its
edit. This applies the variant, then traces the edited lines (its 'src' edits) while grouping the
18 dev originals at seed 0, and prints how often each edited line ran. For a forced identify
option it counts identify calls.   python tools/sweep3c/probe.py VARIANT"""
import importlib
import os
import sys

sys.path[:0] = ['.', 'src']
from tools.sweep3c import variants  # noqa: E402
from tools.sweep3c.stage1 import DEV, METHOD  # noqa: E402


def main(v):
    spec = variants.get(v)
    note = variants.apply(spec)
    lines = {}
    for kind, name, value in spec:
        if kind == 'src':
            mod_name, line = name.rsplit(':', 1)
            path = importlib.import_module(mod_name).__file__  # as srcpatch compiles it
            lines[(path, int(line))] = 0
    files = {p for p, _ in lines}

    def local(frame, event, arg):
        if event == 'line':
            k = (frame.f_code.co_filename, frame.f_lineno)
            if k in lines:
                lines[k] += 1
        return local

    def glob(frame, event, arg):
        return local if frame.f_code.co_filename in files else None
    from lgref.bench import experiments as ex
    from lgref.identify import v2
    calls = [0]
    if getattr(v2.identify, '_sweep_forced', None):
        inner = v2.identify

        def counted(nodes, **kw):
            calls[0] += 1
            return inner(nodes, **kw)
        v2.identify = counted
    sys.settrace(glob)
    try:
        for game in DEV:
            ex.grouping_for(METHOD, ex._nodes(game), 0)
    finally:
        sys.settrace(None)
    out = {'%s:%d' % (os.path.basename(p), l): n for (p, l), n in lines.items()}
    print(v, out, 'identify calls %d' % calls[0] if calls[0] else '')


if __name__ == '__main__':
    main(sys.argv[1])
