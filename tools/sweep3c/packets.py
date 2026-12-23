"""Blind pairwise packets for a sweep finalist (#645), with lgref.bench.v2_review's mechanism:
study 'sweep_<variant>', A/B drawn per game from a seeded generator, folder name a hash.
Unlike v2_review.write, the key goes to a separate directory, not next to packet.md.

    python tools/sweep3c/packets.py VARIANT PACKET_DIR KEY_DIR

Only the dev games where the variant's original-description groups differ from 12k's are
written (stage 1 hashes).
"""
import json
import os
import sys

sys.path[:0] = ['.', 'src']


def main(variant, packet_dir, key_dir):
    from lgref.bench import catalog, methods, v2_review as vr
    from lgref.identify.clauses import load
    from tools.sweep3c import variants
    s1 = json.load(open('.out/s1_%s.json' % variant))['games']
    base = json.load(open('.out/s1_base.json'))['games']
    games = [g for g in base if s1[g]['hash'] != base[g]['hash']]
    # at most 8 packets (user, 2026-12-22): the 6 games whose groups differ most, plus the 2 least
    diff = {g: len({tuple(x) for x in s1[g]['groups']} ^ {tuple(x) for x in base[g]['groups']}) for g in games}
    ranked = sorted(games, key=lambda g: (-diff[g], g))
    games = ranked if len(ranked) <= 8 else ranked[:6] + ranked[-2:]
    study = 'sweep_' + variant
    vr.STUDIES[study] = (study, 'lgref_v23_c3f12k')
    nodes = {g: load(catalog.game_path(g)) for g in games}
    ref = {g: methods.V2_METHODS['lgref_v23_c3f12k'](nodes[g], seed=0) for g in games}
    variants.apply(variants.get(variant))
    out = []
    for g in games:
        var = methods.V2_METHODS['lgref_v23_c3f12k'](nodes[g], seed=0)
        text, key = vr.build(study, g, var, ref[g])
        where = vr.folder(study, g, review_dir=packet_dir)
        os.makedirs(where, exist_ok=True)
        kd = os.path.join(key_dir, study, g)
        os.makedirs(kd, exist_ok=True)
        key['folder'] = where
        with open(os.path.join(kd, 'key.json'), 'w') as f:
            json.dump(key, f, indent=1, sort_keys=True)
        if text is not None:
            with open(os.path.join(where, 'packet.md'), 'w') as f:
                f.write(text + '\n')
        out.append((g, where, text is not None))
    for g, where, written in out:
        print(g, where, 'packet' if written else 'identical')


if __name__ == '__main__':
    main(*sys.argv[1:4])
