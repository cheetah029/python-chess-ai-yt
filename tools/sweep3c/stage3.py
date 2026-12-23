"""Stage 3a (#645): removal-check rows of 12k under a variant, at the final run's measuring code
(run with PYTHONPATH=<.agents/f1p_rec>:<.agents/f1p_rec>/src:<this clone>) and a COPY of the final
run's row cache, so only new removal texts are played.
usage: stage3.py VARIANT GAME OUT.json CACHE"""
import glob, os, sys


def main(v, game, out, cache):
    from tools.sweep3c import variants
    note = variants.apply(variants.get(v))
    from lgref.bench import v22_display as vd
    hits = glob.glob(os.path.join(cache, 'refs_%s_*.pkl.gz' % game))
    assert len(hits) == 1, hits
    key = os.path.basename(hits[0])[len('refs_%s_' % game):-len('.pkl.gz')]
    vd.cache_key = lambda g, t: key
    vd.run([game], ['lgref_v23_c3f12k'], out=out, cache=cache)
    print('done', v, game, note)


if __name__ == '__main__':
    main(*sys.argv[1:5])
