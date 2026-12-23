"""score.py GAME.gdl GAME.key.json OUT.json: both versions, seeds 0-4, BCubed against the key, and consistency on scramble/reorder."""
import json, sys, os
C='/Users/ag/Code/python-chess-ai-yt/.agents/v23amend'; sys.path[:0]=[C,C+'/src']
from ggp.infix import parse_infix
from lgref.identify.clauses import normalize
from lgref.identify import v23_order; assert v23_order.__file__.startswith(C) and v23_order.RUNS==32
from lgref.bench import metrics, rewrites as R
from lgref.bench.experiments import grouping_for, project, _with_singletons
gdl,keyf,out=sys.argv[1:4]; forms=parse_infix(open(gdl).read()); nodes=normalize(forms); n=len(nodes)
key=json.load(open(keyf)); ref={i:{k for k,v in key.items() if i in v} for i in range(n)}
def labels(g,ns): m=g.membership(); return _with_singletons({i:set(m[x.node_id]) for i,x in enumerate(ns)})
rec={'game':os.path.basename(gdl)[:-4],'n':n,'rules':len(key),'methods':{}}
for m in ('lgref_v23_c3f12k','lgref_v23_c3f12l'):
    e=rec['methods'][m]={'f1':[],'precision':[],'recall':[],'scramble':[],'reorder':[]}
    for s in range(5):
        g=grouping_for(m,nodes,s); got=labels(g,nodes); b=metrics.bcubed(got,ref)
        for k in ('f1','precision','recall'): e[k].append(b[k])
        if s==0:
            pos={x.node_id:i for i,x in enumerate(nodes)}; e['groups']=sorted(sorted(pos[y] for y in x) for x in g.groups)
        for w in ('scramble','reorder'):
            nf,prov=R.rewrite(w,forms,seed=s) if 'seed' in R.rewrite.__code__.co_varnames else R.rewrite(w,forms)
            ns=normalize(nf); h=_with_singletons(project(grouping_for(m,ns,s),prov,n))
            e[w].append(metrics.bcubed(h,got,list(range(n)))['f1'])
json.dump(rec,open(out,'w'),indent=1)
print(rec['game'],n,'same groups' if rec['methods']['lgref_v23_c3f12k']['groups']==rec['methods']['lgref_v23_c3f12l']['groups'] else 'DIFFER',{m[-3:]:{k:round(sum(v)/5,4) for k,v in e.items() if k!='groups'} for m,e in rec['methods'].items()})
