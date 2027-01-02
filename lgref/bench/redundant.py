"""Rewordings that add redundancy (the user, 2027-01-01): each says something twice, or adds what is always or never so. Play is unchanged.
Each returns (forms, {new position: {positions of the original}})."""
import random
def var(x): return isinstance(x,str) and x.startswith('?')
def same(F): return {i:{i} for i in range(len(F))}
def rules(F,kinds=None): return [i for i,f in enumerate(F) if f[0]=='<=' and (kinds is None or (f[1] if isinstance(f[1],str) else f[1][0]) in kinds)]
def pick(F,seed,n,kinds=None):
    q=rules(F,kinds); random.Random(seed).shuffle(q); return sorted(q[:n])
def put_in(F,extra):
    """`extra`: [(after which position, form, origin)]"""
    out,prov=[],{}
    for i,f in enumerate(F):
        prov[len(out)]={i}; out.append(f)
        for at,g,o in extra:
            if at==i: prov[len(out)]={o}; out.append(g)
    return out,prov
def repeated_condition(F,seed=0,n=6):                # a & b  ->  a & b & a
    G=list(F)
    for i in pick(F,seed,n): G[i]=F[i]+(F[i][2],)
    return G,same(F)
def covered_case(F,seed=0,n=4):                      # beside a rule, the same rule with one more condition
    facts=sorted({str(t[1]) for f in F if f[0]=='<=' for t in f[2:] if isinstance(t,tuple) and t[0]=='true'})
    extra=[]
    for i in pick(F,seed,n,None):
        t=next((t for f in F if f[0]=='<=' and f is not F[i] for t in f[2:] if isinstance(t,tuple) and t[0]=='true'),None)
        if t is None: continue
        def fresh(x): return tuple(fresh(y) for y in x) if isinstance(x,tuple) else x+'_r' if var(x) else x
        extra.append((i,F[i]+(fresh(t),),i))
    return put_in(F,extra)
def always_true(F,seed=0,n=6):                       # a condition under a name that always holds
    r=next(f[1] for f in F if f[0]=='role'); G=list(F); at=pick(F,seed,n)
    for i in at: G[i]=F[i]+(('always_so',),)
    return put_in(G,[(at[0],('<=',('always_so',),('role',r)),at[0])]) if at else (G,same(F))
def never_denied(F,seed=0,n=6):                      # ~never, where never cannot hold
    r=next(f[1] for f in F if f[0]=='role'); G=list(F); at=pick(F,seed,n)
    for i in at: G[i]=F[i]+(('not',('never_so',)),)
    return put_in(G,[(at[0],('<=',('never_so',),('role',r),('not',('role',r))),at[0])]) if at else (G,same(F))
def dead_rule(F,seed=0,n=4):                         # a copy of a rule that asks something and its opposite
    extra=[]
    for i in pick(F,seed,n*4):
        t=next((t for t in F[i][2:] if isinstance(t,tuple) and t[0]=='true'),None)
        if t is not None and len(extra)<n: extra.append((i,F[i]+(('not',t),),i))
    return put_in(F,extra)
def same_rule_twice(F,seed=0,n=6):                   # the conditions in another order and other variables, beside the rule
    def other(x): return tuple(other(y) for y in x) if isinstance(x,tuple) else x+'_b' if var(x) else x
    return put_in(F,[(i,('<=',other(F[i][1]))+tuple(map(other,reversed(F[i][2:]))),i) for i in pick(F,seed,n)])
def split_on_a_fact(F,seed=0,n=3):                   # a rule as its two cases, a fact holds or does not
    t=next((f[1] for f in F if f[0]=='init' and isinstance(f[1],tuple)),None)
    if t is None: return list(F),same(F)
    G=list(F); extra=[]
    for i in pick(F,seed,n): G[i]=F[i]+(('true',t),); extra.append((i,F[i]+(('not',('true',t)),),i))
    return put_in(G,extra)
def double_denial(F,seed=0,n=4):                     # f  ->  ~not_f, not_f :- ~f, for a fact without variables
    G=list(F); extra=[]; k=0
    for i in pick(F,seed,60):
        for j,t in enumerate(F[i][2:],2):
            if isinstance(t,tuple) and t[0]=='true' and not any(var(x) for x in (t[1][1:] if isinstance(t[1],tuple) else ())) and k<n:
                G[i]=F[i][:j]+(('not',('denied%d'%k,)),)+F[i][j+1:]; extra.append((i,('<=',('denied%d'%k,),('not',t)),i)); k+=1; break
    return put_in(G,extra)
#: every kind, by name
ALL=dict(repeated_condition=repeated_condition,covered_case=covered_case,always_true=always_true,never_denied=never_denied,dead_rule=dead_rule,same_rule_twice=same_rule_twice,split_on_a_fact=split_on_a_fact,double_denial=double_denial)
