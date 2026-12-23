"""Royal Chess (776 statements) scored against the page's hand categories: METHOD SEED. Inspection only."""
import sys, json, collections, time
sys.path[:0]=['.','src']
from ggp.infix import parse_infix
from lgref.identify.clauses import normalize
from lgref.bench.experiments import grouping_for
method,seed=sys.argv[1],int(sys.argv[2]); R='/Users/ag/Code/python-chess-ai-yt/'
nodes=normalize(parse_infix(open(R+'docs/gdl/integrated.gdl').read()))
P=json.load(open(R+'.agents/royal-groupings/page776/data.json'))['statements']; assert len(P)==len(nodes)==776
cat=[s['cat'] for s in P]; pos={n.node_id:i for i,n in enumerate(nodes)}
t=time.time(); g=grouping_for(method,nodes,seed); sec=time.time()-t
groups=[sorted(pos[s] for s in x) for x in g.groups]
tot=pure=one=0; pairs=set()
for x in groups:
    c=collections.Counter(cat[i] for i in x); tot+=len(x); pure+=max(c.values()); one+=len(c)==1
    pairs|={(a,b) for k,a in enumerate(x) for b in x[k+1:]}
right=sum(cat[a]==cat[b] for a,b in pairs)
want=sum(v*(v-1)//2 for v in collections.Counter(cat).values())
json.dump(groups,open('%s/royal_%s_%d.json'%(sys.argv[3],method,seed),'w'))
print(method,'seed',seed,'groups',len(groups),'largest',max(map(len,groups)),'singles',sum(len(x)==1 for x in groups),'one-category',one,'(%.0f%%)'%(100*one/len(groups)),'alignment %.3f'%(pure/tot),'right pairs',right,'wrong',len(pairs)-right,'precision %.3f recall %.3f'%(right/len(pairs),right/want),'%.0fs'%sec)
