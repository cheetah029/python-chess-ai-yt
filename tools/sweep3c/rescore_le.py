"""Variation (#645, coordinator decision 2026-12-22): score 12k with the 'useful removal' bound
as <= instead of <, from the existing records (no play). usage: rescore_le.py OUT RESULT [le|lt]"""
import sys
sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv, removal_touching as rt


def working_first_le(cands, statements, sizes):
    useful = [c for c in cands if rt._touched(c[0]) & statements and sizes.get(c[3]) is not None
              and c[1]['exactness'] <= sizes[c[3]]]
    working = [c[1]['exactness'] for c in useful if rt._valid(c[0])]
    if working:
        return min(working)
    rest = [c[1]['exactness'] for c in useful]
    return min(rest) if rest else None


if sys.argv[3] == 'le':
    rt.working_first = working_first_le
fv.main(['--version', 'lgref_v23_c3f12k', '--sizes', 'docs/paper-a/runs/reference_sizes_dev.json',
         sys.argv[1], sys.argv[2]])
