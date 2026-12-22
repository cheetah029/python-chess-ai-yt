"""12k's dev records (#634), measured exactly as the final run's (`.agents/final`, main at 3c0d3f6).

Run from a tree whose MEASURING code is the final run's (behaviour, probes, wellformed, ablation_metrics,
v22_display, equal_count as at 3c0d3f6; the eqcount base cd87baa has them) plus 12k's method. The row cache
is the final run's (a copy); its key is the final run's key for the game, found in the cache, because
probes.py differs from 3c0d3f6 only in games_with_variants, which the removal check does not call.

usage: python tools/final12k/records.py disp|egc GAME OUT.json --cache DIR"""
import glob
import os
import sys

sys.path[:0] = ['.', 'src']


def final_key(game, cache):
    hits = glob.glob(os.path.join(cache, 'refs_%s_*.pkl.gz' % game))
    if len(hits) != 1:
        raise RuntimeError('expected one cached reference file for %s, found %d' % (game, len(hits)))
    return os.path.basename(hits[0])[len('refs_%s_' % game):-len('.pkl.gz')]


def main(argv):
    mode, game, out = argv[0], argv[1], argv[2]
    cache = argv[argv.index('--cache') + 1]
    from lgref.bench import v22_display as vd
    key = final_key(game, cache)
    vd.cache_key = lambda g, t: key
    if mode == 'disp':
        vd.run([game], ['lgref_v23_c3f12k'], out=out, cache=cache)
    elif mode == 'egc':
        from lgref.bench import equal_count
        methods = ['random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f',
                   'lgref_v23_c3f12i', 'lgref_v23_c3f12j', 'lgref_v23_c3f12k']
        equal_count.run(game, methods, 'lgref_v23_c3f12k', out, cache)
    else:
        raise ValueError(mode)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
