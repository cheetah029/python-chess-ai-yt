"""Count how often v2.definitions_whole reaches its last tie (#653): a definition tied between groups on
count, total weight and size. Up to 4a7499b a hash of the texts then picked the group; V2.3 now gives the
definition its own group. `install()` returns the counter; the function's behaviour is unchanged."""
import inspect

LINE = 'ranked = sorted((digest(k), k) for k in tied)'


def install():
    from lgref.identify import v2
    text = inspect.getsource(v2.definitions_whole)
    if text.count(LINE) != 1:
        raise ValueError('the tie line occurs %d times' % text.count(LINE))
    count = {'calls': 0, 'full_ties': 0}
    new = text.replace(LINE, LINE + "; _reach['full_ties'] += 1")
    first = '    import hashlib\n'
    if new.count(first) != 1:
        raise ValueError('definitions_whole does not start as expected')
    new = new.replace(first, first + "    _reach['calls'] += 1\n")
    v2.__dict__['_reach'] = count
    exec(compile(new, v2.__file__ + ' (counted)', 'exec'), v2.__dict__)  # nosec B102: this repository's code
    return count
