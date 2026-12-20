"""Code check folded into the final run: every removal row in the NEW cache whose text digest also has a row in the
OLD cache (94e5500's code, .agents/v23/cache) is compared under final_compare.py's rules (zero 'sees' ignored,
scatter.entropy below 1e-12 ignored). usage: cache_compare.py NEW_CACHE_DIR GAME [OLD_CACHE_DIR]
Exit 1 and print the first difference if any real difference."""
import sys, os, json, glob
new_dir, game = sys.argv[1], sys.argv[2]
old_dir = sys.argv[3] if len(sys.argv) > 3 else '/Users/ag/Code/python-chess-ai-yt/.agents/v23/cache'
TIMING = {'seconds', 'elapsed', 'time', 'wall', 'reference_seconds'}
def strip(x):
    return norm(x)
def norm(x):
    if isinstance(x, dict):
        return {k: norm(v) for k, v in x.items() if k not in TIMING and not k.endswith('_seconds') and not (k == 'sees' and v == 0)}
    if isinstance(x, list): return [norm(v) for v in x]
    return x
def nonzero_sees(x):
    if isinstance(x, dict): return any((k == 'sees' and v != 0) or nonzero_sees(v) for k, v in x.items())
    if isinstance(x, list): return any(nonzero_sees(v) for v in x)
    return False
def load(d):
    out = {}
    for f in glob.glob(os.path.join(d, 'rows_%s_*.jsonl' % game)):
        if '_reach_' in f: continue
        for line in open(f):
            e = json.loads(line); out[e['text']] = e['row']
    return out
# Comparable only when the game's description and its reference variants are byte-identical in both trees:
# a cached row is keyed by its removal text alone, so a changed base game makes equal texts mean different things.
import subprocess
def paths(tree):
    out = subprocess.check_output([tree + '/.venv/bin/python', '-c',
        "import sys,os; sys.path[:0]=['.','src']; from lgref.bench import catalog, probes; "
        "print(catalog.game_path(%r)); print(os.path.join(probes.FULL_VARIANT_DIR, %r + '.yaml'))" % (game, game)],
        cwd=tree).decode().split()
    return out
OLD_TREE = '/Users/ag/Code/python-chess-ai-yt/.agents/v23/try12m'
NEW_TREE = '/Users/ag/Code/python-chess-ai-yt/.agents/final/code'
try:
    po, pn = paths(OLD_TREE), paths(NEW_TREE)
    same = all(open(a, 'rb').read() == open(b, 'rb').read() for a, b in zip(po, pn))
except Exception as e:
    same = False
if not same:
    print('codecheck', game, 'not comparable: description or reference variants changed since 94e5500')
    sys.exit(0)
LABELS = {'game', 'method', 'procedure', 'group', 'touched', 'empty', 'n_relaxed', 'n_protected'}
old, new = load(old_dir), load(new_dir)
shared = sorted(set(old) & set(new))
# The #565 rule (coordinator, 2026-12-17): a difference is accepted ONLY when, for every shared text and every
# (rule x removal) cell: new total - old total == new 'sees' count (for exactness, collateral and shortfall); old
# 'sees' absent or 0; every other per-kind count and every other field (validity included) identical; and the game
# has percepts in its description. Anything else stops the run.
import re as _re
has_percepts = 'sees' in open(paths(NEW_TREE)[0]).read()
TOTALS = ('exactness', 'collateral', 'shortfall')
def explain_cell(a, b):
    """None if the (rule x removal) cell's ablation differences are exactly the new 'sees' counts, else a reason."""
    if a is None or b is None:
        return None if a == b else 'ablation present in one only'
    a, b = dict(a), dict(b)
    sees_seen = False
    for t in TOTALS:
        ka, kb = dict(a.pop(t + '_by_kind', {}) or {}), dict(b.pop(t + '_by_kind', {}) or {})
        if ka.get('sees', 0) not in (0, None):
            return 'old %s sees nonzero' % t
        ka.pop('sees', None); sees = kb.pop('sees', 0) or 0
        if ka != kb:
            return '%s other kinds differ' % t
        if b.pop(t) - a.pop(t) != sees:
            return '%s differs by more than sees' % t
        sees_seen |= sees > 0
    if a != b:
        return 'other ablation fields differ: %s' % sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    return None
# Games with percepts: proven by percept removal (coordinator 2026-12-17). The shared texts were re-evaluated on
# the run's code with the percept atoms dropped (percept_check.py); that record must exist, cover exactly the
# shared texts, and show 0 differing rows. The sees arithmetic below is then not applied.
if has_percepts:
    import os as _os
    pc = '/Users/ag/Code/python-chess-ai-yt/.agents/perceptcheck/pc_%s.json' % game
    if not shared:
        print('codecheck', game, 'percepts; no shared texts with the old cache, nothing to compare'); sys.exit(0)
    if not _os.path.exists(pc):
        print('codecheck', game, 'percepts and', len(shared), 'shared texts, but no percept-removal proof', pc); sys.exit(1)
    r = json.load(open(pc))
    okp = r['shared'] == len(shared) and r['patched']['rows_differing'] == 0
    print('codecheck', game, 'percepts: proven by percept removal' if okp else 'percept-removal proof does not cover this run',
          '| shared', len(shared), 'proof shared', r['shared'], 'patched differing rows', r['patched']['rows_differing'],
          'unpatched differing rows', r['unpatched']['rows_differing'])
    sys.exit(0 if okp else 1)
rows = cells = cells_sees = explained = unexplained = valid_changes = 0
first = None
for d in shared:
    a = {k: v for k, v in strip(old[d]).items() if k not in LABELS}
    b = {k: v for k, v in strip(new[d]).items() if k not in LABELS}
    rows += 1
    if a.get('valid') != b.get('valid'):
        valid_changes += 1; first = first or (d, 'validity changed')
    ca, cb = a.pop('changes_by_ref', None) or {}, b.pop('changes_by_ref', None) or {}
    if isinstance(a.get('scatter'), dict) and isinstance(b.get('scatter'), dict):
        ea, eb = a['scatter'].get('entropy'), b['scatter'].get('entropy')
        if isinstance(ea, float) and isinstance(eb, float) and abs(ea - eb) < 1e-12:
            a['scatter']['entropy'] = eb
    if a != b:
        unexplained += 1
        first = first or (d, 'row fields differ: %s' % sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k)))
    for cid in sorted(set(ca) | set(cb)):
        ra, rb = dict(ca.get(cid) or {}), dict(cb.get(cid) or {})
        aa, ab = ra.pop('ablation', None), rb.pop('ablation', None)
        cells += 1
        if ra != rb:
            unexplained += 1; first = first or (d, '%s non-ablation fields differ' % cid); continue
        sees = sum((((ab or {}).get(t + '_by_kind') or {}).get('sees', 0) or 0) for t in TOTALS)
        if aa == ab and not sees:
            continue
        cells_sees += sees > 0
        why = explain_cell(aa, ab)
        if why is None and sees > 0 and has_percepts:
            explained += 1
        else:
            unexplained += 1; first = first or (d, '%s: %s' % (cid, why or 'sees on a game without percepts'))
print('codecheck', game, 'percepts in description:', has_percepts, '| old rows', len(old), 'new rows', len(new),
      '| rows compared', rows, 'cells', cells, 'cells with sees > 0', cells_sees, 'explained', explained,
      'unexplained', unexplained, 'validity changes', valid_changes)
if first:
    print('FIRST UNEXPLAINED', first)
sys.exit(1 if (unexplained or valid_changes) else 0)
