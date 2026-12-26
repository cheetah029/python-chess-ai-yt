"""Decision-bearing AST nodes on V2.3's traced lines, and function pins (#648).

Node kinds: test (If/IfExp/While test, comprehension `if`), compare (each Compare operator), boolop,
call (sorted/sort/min/max/next/any/all/sum, with `key=` noted), firstmatch (a for-loop that breaks or
returns), setiter (a loop or comprehension over a set, frozenset or dict, whose order may matter),
keyword (a keyword argument at a call site), default (a default argument).
"""
import ast
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CALLS = ('sorted', 'sort', 'min', 'max', 'next', 'any', 'all', 'sum')


def _src(node, text):
    return ast.get_source_segment(text, node) or ''


def functions(rel, ran, root=REPO):
    """(name, lineno, end, source hash, entered) of every function in `rel`."""
    text = open(os.path.join(root, rel)).read()
    tree = ast.parse(text)
    lines = text.split('\n')
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            seg = '\n'.join(lines[node.lineno - 1:node.end_lineno])
            body = set(range(node.body[0].lineno, (node.end_lineno or node.lineno) + 1))
            out.append((node.name, node.lineno, node.end_lineno, hashlib.sha256(seg.encode()).hexdigest()[:16],
                        bool(body & ran)))
    return out


def decision_nodes(rel, ran, root=REPO):
    """Every decision-bearing node on a traced line of `rel` (whole statement spans)."""
    text = open(os.path.join(root, rel)).read()
    tree = ast.parse(text)
    lines = text.split('\n')
    stmt_of = {}
    stack = [(tree, 0)]
    while stack:                       # one pass: each node gets its innermost statement's line
        node, cur = stack.pop()
        if isinstance(node, ast.stmt):
            cur = node.lineno
        stmt_of[id(node)] = cur
        stack.extend((c, cur) for c in ast.iter_child_nodes(node))
    out = []

    def add(node, kind, detail):
        ln = node.lineno
        op_free = not any(isinstance(x, ast.Compare) for x in ast.walk(node))
        s = stmt_of.get(id(node), ln)
        if s not in ran and ln not in ran:
            return
        out.append({'file': rel, 'line': ln, 'col': node.col_offset, 'kind': kind, 'detail': detail,
                    'op_free': op_free,
                    'source': lines[ln - 1].strip()[:160]})

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.IfExp, ast.While)):
            add(node.test, 'test', type(node).__name__)
        elif isinstance(node, ast.comprehension):
            for cond in node.ifs:
                add(cond, 'test', 'comprehension-if')
            it = node.iter
            if isinstance(it, ast.Call) and getattr(it.func, 'id', '') in ('set', 'frozenset'):
                add(it, 'setiter', 'comprehension over a set')
        if isinstance(node, ast.Compare):
            for op in node.ops:
                add(node, 'compare', type(op).__name__)
        elif isinstance(node, ast.BoolOp):
            add(node, 'boolop', type(node.op).__name__)
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', '')
            if name in CALLS:
                key = any(k.arg == 'key' for k in node.keywords)
                add(node, 'call', name + ('(key=)' if key else ''))
            for k in node.keywords:
                if k.arg:
                    add(k.value, 'keyword', k.arg)
        elif isinstance(node, ast.For):
            if any(isinstance(n, (ast.Break, ast.Return)) for n in ast.walk(node)):
                add(node, 'firstmatch', 'for-loop with break/return')
            it = node.iter
            if isinstance(it, ast.Call) and getattr(it.func, 'id', '') in ('set', 'frozenset'):
                add(it, 'setiter', 'loop over a set')
            if isinstance(it, ast.Call) and getattr(it.func, 'attr', '') in ('items', 'keys', 'values'):
                add(it, 'setiter', 'loop over a dict view')
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                add(d, 'default', node.name)
    return out
