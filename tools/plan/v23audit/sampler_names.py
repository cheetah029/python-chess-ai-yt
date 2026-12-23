"""How much the sampler's NAME order matters (#648 phase 2, item 2): the removal check of 12k and
V2.2 on a sampled dev game, run twice. Once as is; once with legal moves and roles ordered by a
hash of their text instead of by name, which is exactly what a consistent renaming does to the
sampler (it changes only the order rng.choice draws from). Per-rule working_first verdicts of 12k
against V2.2 are compared.

    python tools/plan/v23audit/sampler_names.py OUT.json WORK GAME [GAME ...]
"""
import hashlib
import json
import os
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [REPO, os.path.join(REPO, 'src')]
A, B = 'lgref_v23_c3f12k', 'lgref_v22'


def _hkey(term):
    return hashlib.sha256(repr(term).encode('utf-8')).hexdigest()


def run(game, work, hashed):
    import ggp.game as gg
    from lgref.bench import v22_display as vd, removal_touching as rt
    old_key, old_roles = gg._term_key, gg.GGPGame._compute_roles
    if hashed:
        gg._term_key = _hkey

        def roles(self):
            return sorted(old_roles(self), key=_hkey)
        gg.GGPGame._compute_roles = roles
    try:
        cache = os.path.join(work, '%s_%s' % (game, 'hashed' if hashed else 'names'))
        shutil.rmtree(cache, ignore_errors=True)
        vd._LONGEST = {} if hasattr(vd, '_LONGEST') else None
        rec = vd.run([game], [A, B], cache=cache)
    finally:
        gg._term_key, gg.GGPGame._compute_roles = old_key, old_roles
    sizes = json.load(open(os.path.join(REPO, 'docs/paper-a/runs/reference_sizes_dev.json'))).get(game)
    sc = rt.score(rec, A, B, game, 'working_first', sizes=sizes)
    how = rec['setup'][game].get('how', '')
    return sc['rules'], how


def main(out, work, *games):
    os.makedirs(work, exist_ok=True)
    res = {}
    for g in games:
        a, how_a = run(g, work, False)
        b, how_b = run(g, work, True)
        changed = sorted(r for r in set(a) | set(b) if a.get(r) != b.get(r))
        res[g] = {'names': a, 'hashed': b, 'changed_rules': changed, 'how_names': how_a, 'how_hashed': how_b}
        print(g, 'rules', len(a), 'verdicts changed', len(changed), changed, flush=True)
        json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:])
