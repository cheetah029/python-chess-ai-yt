"""The MEASURES' registry (#648 phase 2): every literal, default, module constant, order and random
call on the lines the measures run (tools/plan/v23audit/trace_measures.py on tictactoe, every stream
stage plus the scorer and the review builder), each classified; every decision-bearing node mapped;
every entered function pinned. Same tooling as V2.3's registry.

    python tools/plan/v23audit/measures_registry.py TRACE.json > docs/paper-a/v23-measures-registry.json
"""
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import autoclass  # noqa: E402
import extract  # noqa: E402
import measure_decisions as md  # noqa: E402
import nodemap  # noqa: E402
import nodes as nd  # noqa: E402

IO = re.compile(r"add_argument\(|add_subparsers|json\.dump|makedirs|rmtree|pickle\.dump|round\(time\.time|"
                r"subprocess|'git'|indent=|sort_keys|exist_ok|ignore_errors|required=True|capture_output|"
                r"check=True|text=True|_progress|print\(|\.write\(|hexdigest\(\)\[|digest_size|protocol=|"
                r"encode\(|decode\(|open\(|os\.path|sys\.argv|argv\[")


def decide(it):
    key3 = '%s:%d:%s' % (it['file'], it['line'], it['value'])
    for k in (key3, '%s:%d' % (it['file'], it['line'])):
        if k in md.TABLE:
            return md.TABLE[k]
    if it['kind'] == 'constant':
        name = it['role'].split(':', 1)[1]
        if (it['file'], name) in md.CONSTANTS:
            return md.CONSTANTS[(it['file'], name)]
    if it['kind'] == 'order':
        return ('structural', 'a canonical or reporting order (sorted by content); never decides a value', '', '')
    if it['kind'] == 'random':
        return md.RANDOM
    if IO.search(it['source']):
        return ('structural', 'input, output, logging or a cache file: decides no measured value', '', '')
    auto = autoclass.classify(it)
    if auto:
        return (auto[0], auto[1], '', '')
    try:
        val = ast.literal_eval(it['value'])
    except Exception:
        val = None
    if isinstance(val, str):
        return ('structural', 'a name, label, key or format', '', '')
    if isinstance(val, int) and not isinstance(val, bool) and val in (0, 1) and it['role'] in (
            'assign', 'dictvalue', 'call:get', 'call:setdefault', 'call:fromkeys', 'return'):
        return ('structural', 'a count starting at zero or one', '', '')
    return ('UNDECIDED', '', '', '')


def build(trace):
    lines = {f: ls for f, ls in trace['lines'].items() if f.startswith('lgref/bench/')
             and f not in ('lgref/bench/methods.py',)}
    items = extract.extract({'lines': lines}, static=())
    defaults = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'default'}
    constants = {(i['file'], i['line'], i['value']) for i in items if i['kind'] == 'constant'}
    out = []
    for it in items:
        k3 = (it['file'], it['line'], it['value'])
        if it['kind'] == 'literal' and (k3 in constants or (it['role'] == 'signature' and k3 in defaults)):
            continue
        if it['kind'] == 'literal' and it['role'] == 'signature':
            cls, note, record, flag = (md.M, 'a default of a function the measures do not call', '', '')
        else:
            cls, note, record, flag = decide(it)
        e = dict(it, key='%s:%d:%s:%s' % (it['file'], it['line'], it['kind'], it['value']), cls=cls, note=note,
                 record=record)
        if flag:
            e['arbitrary'] = flag
        out.append(e)
    for key, d in sorted(md.MEASURES.items()):
        out.append(dict(d, key=key, kind='measure'))
    reg = {'items': out, 'lines': lines}
    node_rows = []
    table = md.NODE_LINES
    for n in nodemap.map_nodes(reg):
        how = n['mapped']
        lk = '%s:%d' % (n['file'], n['line'])
        if lk in table:
            how = table[lk]
        if how and how[0] == 'part of' and how[1] == 'choice:order':
            how = ('part of', 'measure:order')
        if how is None and IO.search(n['source']):
            how = ('structural', 'input, output or logging')
        node_rows.append({'key': n['key'], 'col': n['col'], 'detail': n['detail'], 'how': list(how or ('', ''))})
    pins = []
    for rel, ls in sorted(lines.items()):
        for name, a, b, h, entered in nd.functions(rel, set(ls)):
            if entered:
                pins.append({'file': rel, 'function': name, 'line': a, 'end': b, 'sha256_16': h})
    return {'trace_game': trace.get('game'), 'steps': trace.get('steps'), 'lines': lines, 'items': out,
            'nodes': node_rows, 'functions': pins}


if __name__ == '__main__':
    json.dump(build(json.load(open(sys.argv[1]))), sys.stdout, indent=1, ensure_ascii=False)
