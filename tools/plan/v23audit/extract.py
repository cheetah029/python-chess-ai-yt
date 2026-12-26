"""Every literal and hard-coded choice on V2.3's executed lines (#648).

    python tools/plan/v23audit/extract.py TRACE.json > items.json

Items, each with a stable key `file:line:kind:value`:
- `literal`: a constant (number, string, bool, None) in an expression on an executed line,
  docstrings excluded;
- `default`: a constant default of a function whose body ran;
- `constant`: a constant in a module-level assignment whose name an executed line reads (followed
  across modules by attribute name), even when the assignment ran before tracing began;
- `order`: a sort, min or max with a key, a dict or set iteration order fixed by `sorted`, i.e. a
  tie-break or ordering choice on an executed line;
- `random`: a call into `random` (seed derivation and shuffles).
"""
import ast
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _docstrings(tree):
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], 'value', None), ast.Constant) \
                    and isinstance(body[0].value.value, str):
                out.add(id(body[0].value))
    return out


def _const(node):
    return isinstance(node, ast.Constant) and not isinstance(node.value, bytes)


def _fmt(v):
    return repr(v)


def _parents(tree):
    par = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            par[id(child)] = node
    return par


def _role(node, par):
    """Where a constant sits: used by the classifier."""
    p = par.get(id(node))
    chain = []
    cur = node
    while p is not None and len(chain) < 6:
        chain.append(type(p).__name__)
        if isinstance(p, ast.arguments):
            return 'signature', chain
        if isinstance(p, ast.Subscript) and cur is not p.value:
            return 'subscript', chain
        if isinstance(p, ast.Compare):
            return 'compare', chain
        if isinstance(p, ast.Raise) or (isinstance(p, ast.Call) and isinstance(p.func, ast.Name)
                                        and p.func.id in ('ValueError', 'KeyError', 'TypeError',
                                                          'AssertionError', 'RuntimeError')):
            return 'message', chain
        if isinstance(p, ast.Assert):
            return 'assert', chain
        if isinstance(p, ast.keyword):
            return 'keyword:' + str(p.arg), chain
        if isinstance(p, ast.Call):
            f = p.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', '')
            return 'call:' + name, chain
        if isinstance(p, ast.AugAssign):
            return 'augassign', chain
        if isinstance(p, ast.BinOp):
            return 'binop:' + type(p.op).__name__, chain
        if isinstance(p, ast.Dict):
            return ('dictkey' if any(k is cur for k in p.keys) else 'dictvalue'), chain
        if isinstance(p, (ast.Assign, ast.AnnAssign)):
            return 'assign', chain
        if isinstance(p, ast.Return):
            return 'return', chain
        if isinstance(p, ast.JoinedStr) or isinstance(p, ast.FormattedValue):
            return 'fstring', chain
        cur = p
        p = par.get(id(p))
    return 'other', chain


_BODIES = ('body', 'orelse', 'finalbody', 'handlers')


def _executed_nodes(tree, executed):
    """Every expression node of every statement whose first line ran, including the statement's
    continuation lines (a multi-line call or signature), but not the bodies of compound statements
    (their own statements are checked on their own lines)."""
    out = []
    for stmt in ast.walk(tree):
        if not isinstance(stmt, (ast.stmt, ast.excepthandler)) or stmt.lineno not in executed:
            continue
        stack = [c for f, v in ast.iter_fields(stmt) if f not in _BODIES
                 for c in (v if isinstance(v, list) else [v]) if isinstance(c, ast.AST)]
        while stack:
            node = stack.pop()
            if isinstance(node, ast.stmt):
                continue
            node._v23_stmt = stmt.lineno
            out.append(node)
            stack.extend(ast.iter_child_nodes(node))
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
    return out


#: Files audited STATICALLY: every line, run or not (a superset of the executed path, so a branch
#: the traced inputs never took cannot be missed). Other files are audited on their traced lines.
STATIC = ('lgref/identify/v23.py', 'lgref/identify/v23_order.py', 'lgref/identify/v23_lone.py', 'lgref/identify/v2.py',
          'lgref/identify/cluster.py', 'lgref/identify/graph.py', 'lgref/identify/clauses.py',
          'lgref/identify/heldout_guard.py')


def extract(trace, root=REPO, static=STATIC):
    ran = {f: set(v) for f, v in trace['lines'].items()}
    lines = dict(ran)
    for rel in static:
        if os.path.exists(os.path.join(root, rel)):
            n = len(open(os.path.join(root, rel)).read().split('\n'))
            lines[rel] = set(range(1, n + 1))
            ran.setdefault(rel, set())
    items = {}
    referenced = set()
    referenced_ran = set()
    trees = {}
    for rel in lines:
        src = open(os.path.join(root, rel)).read()
        trees[rel] = (ast.parse(src), src.split('\n'))
    for rel, (tree, text) in trees.items():
        for node in _executed_nodes(tree, lines[rel]):
            name = node.id if isinstance(node, ast.Name) else (
                node.attr if isinstance(node, ast.Attribute) else None)
            if name:
                referenced.add(name)
                if node._v23_stmt in ran.get(rel, ()):
                    referenced_ran.add(name)

    def add(rel, line, kind, value, text, role='', func='', stmt=None):
        key = '%s:%d:%s:%s' % (rel, line, kind, value)
        did = (stmt if stmt is not None else line) in ran.get(rel, ())
        if key in items:
            items[key]['ran'] = items[key]['ran'] or did
            return
        items[key] = {'file': rel, 'line': line, 'kind': kind, 'value': value, 'role': role,
                      'function': func, 'source': text[line - 1].strip()[:200], 'ran': did}

    entered = {}
    for rel, (tree, text) in trees.items():
        spans = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                body = set(range(node.body[0].lineno, (node.end_lineno or node.lineno) + 1))
                spans.append((node.lineno, node.end_lineno or node.lineno, bool(body & ran.get(rel, set()))))
        entered[rel] = spans
    for rel, (tree, text) in trees.items():
        executed = lines[rel]
        docs = _docstrings(tree)
        par = _parents(tree)
        funcs = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                body_lines = set(range(node.body[0].lineno, (node.end_lineno or node.lineno) + 1))
                funcs[id(node)] = node
                if body_lines & executed:
                    body_ran = bool(body_lines & ran.get(rel, set()))
                    for d in list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]:
                        for c in ast.walk(d):
                            if _const(c):
                                add(rel, c.lineno, 'default', _fmt(c.value), text, 'default', node.name,
                                    stmt=node.body[0].lineno if body_ran else -1)
                                if body_ran:
                                    items['%s:%d:default:%s' % (rel, c.lineno, _fmt(c.value))]['ran'] = True
        # function of each line
        owner = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for ln in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                    if ln not in owner or owner[ln][0] < node.lineno:
                        owner[ln] = (node.lineno, node.name)
        for node in _executed_nodes(tree, executed):
            ln = getattr(node, 'lineno', None)
            if ln is None:
                continue
            fn = owner.get(ln, (0, '<module>'))[1]
            if _const(node) and id(node) not in docs:
                role, _ = _role(node, par)
                if role != 'default':
                    add(rel, ln, 'literal', _fmt(node.value), text, role, fn, stmt=node._v23_stmt)
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', '')
                if name in ('sorted', 'sort', 'min', 'max') and any(k.arg == 'key' for k in node.keywords):
                    add(rel, ln, 'order', name + '(key=...)', text, 'order', fn, stmt=node._v23_stmt)
                base = f.value.id if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) else ''
                if base == 'random' or name in ('Random', 'shuffle', 'seed', 'run_seeds'):
                    add(rel, ln, 'random', name, text, 'random', fn, stmt=node._v23_stmt)
        # module constants read on executed lines
        for node in tree.body:
            targets = []
            if isinstance(node, ast.Assign):
                targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                targets = [node.target.id]
            if targets and set(targets) & referenced:
                for c in ast.walk(node.value if hasattr(node, 'value') and node.value is not None else node):
                    if _const(c) and id(c) not in docs:
                        role, _ = _role(c, par)
                        add(rel, c.lineno, 'constant', _fmt(c.value), text, 'module:' + targets[0], '<module>',
                            stmt=node.lineno if set(targets) & referenced_ran else -1)
    for it in items.values():
        inner = [sp for sp in entered.get(it['file'], ()) if sp[0] <= it['line'] <= sp[1]]
        # the innermost function holding the item; module level counts as entered
        it['function_ran'] = max(inner)[2] if inner else True
    return sorted(items.values(), key=lambda x: (x['file'], x['line'], x['kind'], x['value']))


if __name__ == '__main__':
    json.dump(extract(json.load(open(sys.argv[1]))), sys.stdout, indent=0)
