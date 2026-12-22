"""Score 12k (#634) with the official scorer `lgref.bench.final_verdict`, against V0, V1, V2.0, V2.1, V2.2, C3F,
12i and 12j. usage (from a tree with final_verdict including #633): python tools/final12k/score.py OUT RESULT"""
import collections
import sys

sys.path[:0] = ['.', 'src']
from lgref.bench import final_verdict as fv  # noqa: E402

fv.A = 'lgref_v23_c3f12k'
fv.VERSIONS = collections.OrderedDict(list(fv.VERSIONS.items()) + [('V2.3 (12i)', 'lgref_v23_c3f12i'),
                                                                     ('V2.3 (12j)', 'lgref_v23_c3f12j')])
fv.INV_VERSIONS = fv.INV_VERSIONS + ('V2.3 (12i)', 'V2.3 (12j)')
fv.EXP1_VERSIONS = fv.EXP1_VERSIONS + ('V2.3 (12i)', 'V2.3 (12j)')

if __name__ == '__main__':
    sys.exit(fv.main(sys.argv[1:]))
