"""Source-level variants for the sweep (#645): change a literal or a short expression at a given
line of a module, recompile only the enclosing top-level function or method, and rebind it in
place, so every caller sees the change. Nothing on disk changes.

    patch([('lgref.identify.graph', 207, 'max(3,', 'max(2,'), ...])

- Each (module, line, old, new): `old` must occur exactly once on that line.
- Every edit to one module is applied first. Then each enclosing top-level def, or class method,
  is compiled from the edited source, with its real line numbers, and rebuilt on the module's own
  globals.
- The new function object replaces the old one in the module or class, and in every loaded
  module that holds the old object under any name (a `from x import f` copy).
- Each rebuilt function's code (or defaults) must differ from the old one's, or the patch
  raises: an edit that compiles to the same thing has not taken effect.
"""
import ast
import importlib
import sys
import types

_KINDS = (types.FunctionType, staticmethod, classmethod, property)


def _enclosing(tree, line):
    """(class name or None, def node) of the top-level def or class method holding `line`."""
    for node in tree.body:
        if not (node.lineno <= line <= node.end_lineno):
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return None, node
        if isinstance(node, ast.ClassDef):
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and \
                        sub.lineno <= line <= sub.end_lineno:
                    return node.name, sub
            raise ValueError('line %d is in class %s but in no method' % (line, node.name))
        raise ValueError('line %d is module-level code, not in a function' % line)
    raise ValueError('line %d not found' % line)


def _rebuild(old_obj, new_obj, real_globals):
    if isinstance(old_obj, property):
        if old_obj.fset or old_obj.fdel:
            raise ValueError('a property with a setter or deleter is not patchable')
        unwrap, wrap = (lambda o: o.fget), (lambda f: property(f, doc=old_obj.__doc__))
    elif isinstance(old_obj, (staticmethod, classmethod)):
        unwrap, wrap = (lambda o: o.__func__), type(old_obj)
    else:
        unwrap, wrap = (lambda o: o), (lambda f: f)
    old, new = unwrap(old_obj), unwrap(new_obj)
    if old.__closure__:
        raise ValueError('%s has a closure (super() or nesting): not patchable' % old.__qualname__)
    fn = types.FunctionType(new.__code__, real_globals, old.__name__, new.__defaults__, None)
    fn.__kwdefaults__ = new.__kwdefaults__
    fn.__doc__, fn.__qualname__, fn.__module__ = old.__doc__, old.__qualname__, old.__module__
    fn.__dict__.update(old.__dict__)
    if fn.__code__ == old.__code__ and fn.__defaults__ == old.__defaults__ and \
            fn.__kwdefaults__ == old.__kwdefaults__:
        raise ValueError('%s: the edit did not change the compiled function' % old.__qualname__)
    return old, fn, wrap(fn)


def patch(edits):
    """Apply source edits; returns a list of 'module.qualname' rebound."""
    by_mod = {}
    for mod_name, line, old, new in edits:
        by_mod.setdefault(mod_name, []).append((line, old, new))
    swaps, done = [], []
    for mod_name, items in by_mod.items():
        mod = importlib.import_module(mod_name)
        path = mod.__file__
        if path.endswith('.pyc'):
            path = path[:-1]
        lines = open(path).read().split('\n')
        for line, old, new in items:
            text = lines[line - 1]
            if text.count(old) != 1:
                raise ValueError('%s:%d: %r occurs %d times in %r' % (mod_name, line, old, text.count(old), text))
            lines[line - 1] = text.replace(old, new)
        tree = ast.parse('\n'.join(lines), filename=path)
        targets = {}
        for line, _, _ in items:
            cls, node = _enclosing(tree, line)
            targets[(cls, node.name)] = node
        for (cls, name), node in targets.items():
            scratch = dict(mod.__dict__)
            code = compile(ast.Module(body=[node], type_ignores=[]), path, 'exec')
            exec(code, scratch)  # nosec B102: the repository's own source, edited by the sweep
            owner = mod if cls is None else getattr(mod, cls)
            old_obj = owner.__dict__[name]
            if not isinstance(old_obj, _KINDS):
                raise ValueError('%s.%s is a %s' % (mod_name, name, type(old_obj).__name__))
            old_fn, fn, obj = _rebuild(old_obj, scratch[name], mod.__dict__)
            setattr(owner, name, obj)
            swaps.append((old_fn, fn))
            done.append('%s.%s' % (mod_name, fn.__qualname__))
    for m in list(sys.modules.values()):
        d = getattr(m, '__dict__', None)
        if not d or not (getattr(m, '__name__', '') or '').startswith(('lgref', 'tools', 'ggp')):
            continue
        for k, v in list(d.items()):
            for old_fn, fn in swaps:
                if v is old_fn:
                    d[k] = fn
    return done
