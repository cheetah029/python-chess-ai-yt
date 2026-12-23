"""srcpatch on a toy module: a literal in a body, a default, a static method, a `from` copy,
and the checks that refuse an edit that is ambiguous or changes nothing."""
import importlib
import os
import sys
import textwrap

import pytest

sys.path[:0] = [os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))]
from tools.sweep3c import srcpatch  # noqa: E402

TOY = textwrap.dedent('''\
    LIMIT = 5

    def small(xs):
        return [x for x in xs if len(x) >= 2]

    def pick(a, b=2):
        return a * b

    class Box(object):
        @staticmethod
        def floor(n):
            return max(3, n)

        def size(self):
            return len([1, 2]) > 1
    ''')


@pytest.fixture
def toy(tmp_path, monkeypatch):
    pkg = tmp_path / 'lgref_toypkg'
    pkg.mkdir()
    (pkg / '__init__.py').write_text('')
    (pkg / 'toy.py').write_text(TOY)
    (pkg / 'user.py').write_text('from lgref_toypkg.toy import small\n')
    monkeypatch.syspath_prepend(str(tmp_path))
    for m in [m for m in sys.modules if m.startswith('lgref_toypkg')]:
        del sys.modules[m]
    toy = importlib.import_module('lgref_toypkg.toy')
    user = importlib.import_module('lgref_toypkg.user')
    return toy, user


def test_body_literal_and_from_copy(toy):
    mod, user = toy
    assert mod.small(['a', 'ab', 'abc']) == ['ab', 'abc']
    srcpatch.patch([('lgref_toypkg.toy', 4, '>= 2', '>= 3')])
    assert mod.small(['a', 'ab', 'abc']) == ['abc']
    assert user.small is mod.small            # the `from` copy is rebound too
    assert mod.small.__globals__ is mod.__dict__


def test_default(toy):
    mod, _ = toy
    srcpatch.patch([('lgref_toypkg.toy', 6, 'b=2', 'b=4')])
    assert mod.pick(3) == 12


def test_staticmethod_and_method(toy):
    mod, _ = toy
    srcpatch.patch([('lgref_toypkg.toy', 12, 'max(3,', 'max(5,'),
                    ('lgref_toypkg.toy', 15, '> 1', '> 2')])
    assert mod.Box.floor(4) == 5
    assert isinstance(mod.Box.__dict__['floor'], staticmethod)
    assert mod.Box().size() is False


def test_refusals(toy):
    mod, _ = toy
    with pytest.raises(ValueError):           # not on that line
        srcpatch.patch([('lgref_toypkg.toy', 4, '>= 9', '>= 3')])
    with pytest.raises(ValueError):           # module-level code
        srcpatch.patch([('lgref_toypkg.toy', 1, '5', '6')])
    with pytest.raises(ValueError):           # compiles to the same function
        srcpatch.patch([('lgref_toypkg.toy', 4, '>= 2', '>=2')])


def test_two_edits_in_one_function_in_one_call(toy):
    mod, _ = toy
    srcpatch.patch([('lgref_toypkg.toy', 12, 'max(3,', 'max(4,'),
                    ('lgref_toypkg.toy', 12, 'n)', 'n + 1)')])
    assert mod.Box.floor(10) == 11 and mod.Box.floor(0) == 4


def test_variants_batch_src_edits():
    """variants.apply sends every 'src' edit of a variant in one call, so two edits to one function
    both take effect (lone_majority edits two lines of place_lone)."""
    import inspect
    from tools.sweep3c import variants
    src = inspect.getsource(variants.apply)
    assert 'src_edits.append' in src and 'srcpatch.patch(src_edits)' in src


def test_property(tmp_path, monkeypatch):
    pkg = tmp_path / 'lgref_toyprop'
    pkg.mkdir()
    (pkg / '__init__.py').write_text('')
    (pkg / 'p.py').write_text('class A(object):\n    @property\n    def v(self):\n        return 1\n')
    monkeypatch.syspath_prepend(str(tmp_path))
    mod = importlib.import_module('lgref_toyprop.p')
    srcpatch.patch([('lgref_toyprop.p', 4, 'return 1', 'return 2')])
    assert mod.A().v == 2 and isinstance(mod.A.__dict__['v'], property)
