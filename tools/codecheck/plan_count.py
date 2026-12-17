import sys, time; sys.path[:0]=['.','src']
from lgref.bench import experiments as ex, v22_display as vd, equal_count as ec
from lgref.identify import v2
game=sys.argv[1]; M=['random_matched','lgref','lgref_v2','lgref_v21_ra','lgref_v22','lgref_v23_c3f','lgref_v23_c3f12i']
nodes=ex._nodes(game); g=ec._graph(nodes); keys=v2.structural_keys(nodes)
base={m: ex.grouping_for(m,nodes,0) for m in M}
plain=set(); eq=set()
def texts(gr, out):
    for proc in vd.PROCEDURES:
        for k,item,err in vd.display_interventions(nodes,gr,proc):
            if item is not None and not item.empty: out.add(item.text)
for m in M: texts(base[m], plain)
for o in M:
    if o!='lgref_v23_c3f12i':
        for gr in ec.pairwise(base,'lgref_v23_c3f12i',o,nodes,g,keys)[1].values(): texts(gr, eq)
for gr in ec.smallest(base,nodes,g,keys)[1].values(): texts(gr, eq)
print(game, 'plain', len(plain), 'equal-count', len(eq), 'union', len(plain|eq))
