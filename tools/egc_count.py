"""Count the removal texts an equal-count run (#551) needs and how many the row cache already holds; nothing is
evaluated. usage: python tools/egc_count.py GAME METHODS FOCUS CACHE_DIR, run from the repository root."""
import sys, time; sys.path[:0]=['.','src']
from lgref.bench import experiments as ex, v22_display as vd, catalog, equal_count as ec
from lgref.identify import v2
game=sys.argv[1]; methods=sys.argv[2].split(','); focus=sys.argv[3]
t=time.time()
nodes=ex._nodes(game); g=ec._graph(nodes); keys=v2.structural_keys(nodes)
base={m: ex.grouping_for(m,nodes,0) for m in methods}
groupings={}
for o in methods:
    if o!=focus: groupings.update(ec.pairwise(base,focus,o,nodes,g,keys)[1])
k2,allmin=ec.smallest(base,nodes,g,keys); groupings.update(allmin)
text=open(catalog.game_path(game)).read()
store=vd._RowCache(sys.argv[4], game, vd.cache_key(game, text))
texts=set(); cached=set()
for m,gr in groupings.items():
    for proc in vd.PROCEDURES:
        for k,item,err in vd.display_interventions(nodes,gr,proc):
            if item is None or item.empty: continue
            texts.add(item.text)
            if store.get(item.text) is not None: cached.add(item.text)
print(game,'groupings',len(groupings),'k2',k2,'distinct removal texts',len(texts),'cached',len(cached),'new',len(texts)-len(cached),'seconds %.0f'%(time.time()-t))
