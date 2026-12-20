"""requirements.txt lists every third-party package the code imports (#622).

pandas, Pillow and pyperclip were imported but not listed; rebuilding the
venv from requirements.txt (#620) left the game and the result storage
unable to start. This test walks every import in lgref/ and src/ and
checks that each module installed in site-packages maps to a listed
package.
"""
import ast
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# import name -> distribution name, where they differ
DIST = {'PIL': 'pillow', 'yaml': 'pyyaml', 'Cython': 'cython'}


def listed():
    names = set()
    with open(os.path.join(ROOT, 'requirements.txt')) as handle:
        for line in handle:
            line = line.split('#', 1)[0].strip()
            if line:
                names.add(line.split('==')[0].strip().lower())
    return names


def imported_modules(paths):
    found = set()
    for path in paths:
        with open(path) as handle:
            tree = ast.parse(handle.read(), path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                found.update(a.name.split('.')[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 \
                    and node.module:
                found.add(node.module.split('.')[0])
    return found


def third_party(name):
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError):
        return False
    origin = (spec and spec.origin) or ''
    return 'site-packages' in origin


def _sources():
    for top in ('lgref', 'src'):
        for dirpath, dirnames, files in os.walk(os.path.join(ROOT, top)):
            dirnames[:] = [d for d in dirnames if d != 'tests']
            for name in files:
                if name.endswith('.py'):
                    yield os.path.join(dirpath, name)


def test_listed_parses_names_and_comments():
    assert {'pygame', 'pyyaml', 'pillow', 'pandas', 'pyperclip'} <= listed()


def test_imported_modules_on_a_hand_built_file(tmp_path):
    path = tmp_path / 'x.py'
    path.write_text('import a.b\nfrom c import d\nfrom . import e\n'
                    'def f():\n    import g\n')
    assert imported_modules([str(path)]) == {'a', 'c', 'g'}


def test_every_installed_import_is_listed():
    wanted = listed()
    missing = sorted(
        name for name in imported_modules(_sources())
        if third_party(name) and DIST.get(name, name).lower() not in wanted)
    assert not missing, missing
