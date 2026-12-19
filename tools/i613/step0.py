"""#613 step 0, from the final run's #551 records only (no runs): for V2.3 merged down to V0's / V2.1's count (K1),
group-size distributions against the opponent, validity, and for every rule V2.3 loses: collateral vs shortfall.
usage (from the score tree): step0.py OUT_DIR game[,game...]"""
import sys, json, statistics as st, collections
sys.path[:0] = ['.', 'src']
from lgref.bench import v22_display as vd, experiments as ex, equal_count as ec
from lgref.identify import v2
A = 'lgref_v23_c3f12i'
out, games = sys.argv[1], sys.argv[2].split(',')
for game in games:
    rec = json.load(open('%s/egc_%s.json' % (out, game)))
    nodes = ex._nodes(game); g = ec._graph(nodes); keys = v2.structural_keys(nodes)
    for opp in ('random_matched', 'lgref_v21_ra'):
        base = {m: ex.grouping_for(m, nodes, 0) for m in (A, opp)}
        k, pair = ec.pairwise(base, A, opp, nodes, g, keys)
        a, b = '%s|%s' % (A, opp), '%s|%s' % (opp, A)
        sa = sorted((len(x) for x in ec.displayed(pair[a])), reverse=True)
        sb = sorted((len(x) for x in ec.displayed(pair[b])), reverse=True)
        va = vd.validity_by_game(rec, a, 'ownership')[0].get(game); vb = vd.validity_by_game(rec, b, 'ownership')[0].get(game)
        ca, cb = vd.closest_by_rule(rec, a, 'ownership'), vd.closest_by_rule(rec, b, 'ownership')
        why = collections.Counter(); sizes = []
        for r in sorted(set(ca) & set(cb)):
            xa, xb = ca[r][1], cb[r][1]
            if xa['exactness'] > xb['exactness']:
                d_coll = xa['collateral'] - xb['collateral']; d_short = xa['shortfall'] - xb['shortfall']
                why['collateral' if d_coll >= d_short else 'shortfall'] += 1
                sizes.append(len(ca[r][0]['touched'] or ()) - len(cb[r][0]['touched'] or ()))
        only_b = len(set(cb) - set(ca)); only_a = len(set(ca) - set(cb))
        print('%-15s vs %-14s k=%-3d V2.3-merged sizes top %s median %s | opp top %s median %s | valid %s vs %s | '
              'lost rules by %s; lost-rule touched-size diff (V2.3 - opp) median %s | rules only opp has a valid removal: %d, only V2.3: %d'
              % (game, opp, k, sa[:4], st.median(sa), sb[:4], st.median(sb), va, vb, dict(why),
                 st.median(sizes) if sizes else '-', only_b, only_a), flush=True)
