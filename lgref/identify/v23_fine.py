"""The finer rules asked for on 2027-01-01 (#660), as a last step over the groups of V2.3. DRAFT. Steps: S setup, M kinds of moves, R marks set by several kinds, E endings by cause, H definitions by use."""
import collections
from lgref.identify import v23_order as v
from lgref.identify.v23_order import _head_name,_var,_variables
def lit(t,no=False):
    """[(name, denied, first constant)] of a condition, `true(f(..))` read as f."""
    if isinstance(t,str): return [(t,no)]
    if t[0]=='not': return lit(t[1],not no)
    if t[0] in('or','and'): return [x for y in t[1:] for x in lit(y,no)]
    if t[0]=='true': return [('true:'+(t[1] if isinstance(t[1],str) else t[1][0]),no)]
    if t[0]=='does': return [('does',no)]
    return [(t[0],no)]
def body(n): return n.raw[2:] if n.raw[0]=='<=' else ()
def asked_moves(n):
    out=[]
    def go(t):
        if isinstance(t,tuple):
            if t and t[0]=='does' and len(t)==3: out.append(t[2])
            else: [go(x) for x in t]
    go(body(n)); return out
STEPS='SMRTABCEH'


def finer(nodes,groups,steps=STEPS):
    by={n.node_id:n for n in nodes}; G=[set(g) for g in groups]; roles={n.raw[1] for n in nodes if n.head_kind=='role'}
    parted=set()
    def take(ids):
        ids=set(ids)
        for g in G: g-=ids
        if ids: G.append(ids)
    if steps:
        for i in [n.node_id for n in nodes if sum(n.node_id in g for g in G)>1]:
            if by[i].head_kind in('derived','fact'): take({i})
            else:
                for g in sorted((g for g in G if i in g),key=len)[1:]: g.discard(i)
    defs=collections.defaultdict(list)
    for n in nodes:
        if n.head_kind in('derived','fact'): defs[_head_name(n.raw)].append(n)
    dyn=set()                                                       # names that read the state or a move, through others too
    while more:={h for h,q in defs.items() if h not in dyn and any(c.startswith('true:') or c=='does' or c in dyn for n in q for t in body(n) for c,_no in lit(t))}: dyn|=more
    inits=[n for n in nodes if n.raw[0]=='init']; names=v.turn_rules(nodes)
    one=collections.Counter(n.raw[1][0] if isinstance(n.raw[1],tuple) else n.raw[1] for n in inits)
    turn=set(names)|({n.raw[1][0] for n in inits if isinstance(n.raw[1],tuple) and len(n.raw[1])==2 and n.raw[1][1] in roles and one[n.raw[1][0]]==1} if len(roles)>1 else set())
    if 'S' in steps:
        P={n.node_id for n in nodes if n.head_kind=='role'}|{n.node_id for h,q in defs.items() if h not in dyn and all(n.head_kind=='fact' and isinstance(n.raw,tuple) and len(n.raw)==2 and n.raw[1] in roles for n in q) for n in q}
        W={n.node_id for n in inits if isinstance(n.raw[1],tuple) and n.raw[1][0] in turn}
        for x in (P,W,{n.node_id for n in inits}-W): take(x)
    num=lambda x: isinstance(x,str) and x.isdigit()
    E=v.effect_moves([n.raw for n in nodes])
    legal=[n for n in nodes if n.head_kind=='legal' and not _var(v._head(n)[2] if isinstance(v._head(n)[2],str) else v._head(n)[2][0])]
    def key(m): return (m,()) if isinstance(m,str) else (m[0],tuple((k,a) for k,a in enumerate(m[1:]) if not isinstance(a,tuple) and not _var(a)))
    def asks(n): return frozenset(c for t in body(n) for c,no in lit(t) if (c.startswith('true:') and c[5:] not in turn) or c in dyn)
    kinds=collections.defaultdict(list)
    for n in legal:
        m=v._head(n)[2]; name,const=key(m)
        if name not in E: continue
        kinds[name,tuple(x for x in const if not num(x[1])),asks(n)].append(n)
    kind_of={n.node_id:k for k,q in kinds.items() for n in q}
    if 'M' in steps:
        patterns={k:{key(v._head(n)[2]) for n in q} for k,q in kinds.items()}
        def fits(ask,k):
            a,c=key(ask); return any(a==b and all(dict(d).get(i,x)==x for i,x in c) and all(dict(c).get(i,x)==x for i,x in d) for b,d in patterns[k])
        for name in dict.fromkeys(k[0] for k in kinds):
            mine=[k for k in kinds if k[0]==name]
            if len(mine)<2: continue
            core={k:{n.node_id for n in kinds[k]} for k in mine}; shared=set(); near=set().union(*(g for g in G if any(kind_of.get(i) in mine for i in g)))
            for n in nodes:
                A=asked_moves(n)
                if not A or n.node_id not in near or n.head_kind in('terminal','goal') : continue
                hit={k for k in kinds for a in A if fits(a,k)}
                if not hit: continue
                if len(hit)==1: core[hit.pop()].add(n.node_id) if next(iter(hit)) in core else None
                elif hit<=set(mine): shared.add(n.node_id)
            told={_head_name(by[i].raw) for i in shared if by[i].head_kind=='derived'}
            for n in nodes:
                if n.node_id in near and v.fluent(n) and not asked_moves(n) and told & {c for t in body(n) for c,no in lit(t) if no}: shared.add(n.node_id)
            for k in mine: take(core[k])
            take(shared)
    if 'R' in steps:
        marks=collections.defaultdict(list)
        for n in nodes:
            f=v.fluent(n)
            if f and f not in turn and isinstance(n.raw[1][1],tuple) and len(n.raw[1][1])==2 or f and not isinstance(n.raw[1][1],tuple): marks[f].append(n)
        who=lambda f:all(len(n.raw[1])==2 and (not isinstance(n.raw[1],tuple) or n.raw[1][1] in roles) for n in inits if isinstance(n.raw[1],tuple) and n.raw[1][0]==f)
        sets={f:{key(a) for n in q for a in asked_moves(n)} for f,q in marks.items() if who(f)}
        todo=[f for f in sets if len(sets[f])>=2]
        while todo:
            f=todo.pop(); fam={f}|{h for h in sets if h!=f and len(sets[h])>=1 and len({key(a) for a in []})==0 and h in marks and sets[h]&sets[f]}
            todo=[h for h in todo if h not in fam]; take({n.node_id for h in fam for n in marks[h]})
    if 'T' in steps and names:
        pas=set().union(*(p for p,_i,_m in names.values())); home=next((g for g in G if g&pas),None)
        waits={(v._head(n)[2],()) for n in nodes if n.node_id in set().union(*(i for _p,i,_m in names.values())) and isinstance(v._head(n)[2],str)}
        if home is not None and waits:
            go={n.node_id for n in nodes if v.fluent(n) and v.only_keeps(n.raw) and asked_moves(n) and {key(a) for a in asked_moves(n)}<=waits and len(next(g for g in G if n.node_id in g))==1}
            for g in G:
                if g is not home: g-=go
            home|=go
    if 'T' in steps and not names:                                       # no turn: the stages of the game, with who has nothing to do in them
        rules_of=collections.defaultdict(list)
        for n in nodes:
            if v.fluent(n): rules_of[v.fluent(n)].append(n)
        reads=lambda n:{c[5:] for t in body(n) for c,_no in lit(t) if c.startswith('true:')}
        for f,q in rules_of.items():
            if all(reads(n)=={f} and not asked_moves(n) for n in q):
                idle={n.node_id for n in nodes if n.head_kind=='legal' and isinstance(v._head(n)[2],str) and v._head(n)[2] not in E and reads(n)=={f} and not any(c in dyn for t in body(n) for c,_no in lit(t))}
                if idle: take(idle|{n.node_id for n in q})
    if 'A' in steps:
        K=collections.defaultdict(set)                                # a constant that names one kind of move: {constant: statements that allow it}
        for k,q in kinds.items():
            for _i,c in k[1]: K[c]|={n.node_id for n in q}
        placed={a for n in inits if isinstance(n.raw[1],tuple) for a in n.raw[1][1:] if isinstance(a,str)}-roles
        for h,q in defs.items():
            heads=[n.raw[1] if n.raw[0]=='<=' else n.raw for n in q]
            if any(isinstance(x,str) for x in heads): continue
            for k in range(1,min(map(len,heads))):
                val=[x[k] for x in heads]
                if any(isinstance(c,tuple) or num(c) for c in val) or {c for c in val if not _var(c)}<=roles or len({c for c in val if not _var(c)})<2: continue
                if not any(n.raw[0]=='<=' for n in q) and not {c for c in val if not _var(c)}<=set(K): break
                # kinds of things that stand on the board, or kinds of moves; a direction or a name in a list of choices is neither
                if len({c for c in val if c in placed or c in K})<2: break
                if any(asked_moves(n) for n in q): break                 # what a move changes: with that move
                by_c={c:frozenset(tuple(sorted({x for t in body(n) for x,_no in lit(t)})) for n,x0 in zip(q,val) if x0==c) for c in set(val) if not _var(c)}
                if any(n.raw[0]=='<=' for n in q) and 2*len(set(by_c.values()))<=len(by_c): break       # a list told alike, such as prices
                for c in dict.fromkeys(c for c in val if not _var(c)):
                    mine={n.node_id for n,x in zip(q,val) if x==c}; home=[g for g in G if g&K.get(c,set())]
                    if c in K and len(home)==1:
                        for g in G:
                            if g is not home[0]: g-=mine
                        home[0]|=mine
                    elif any(n.raw[0]=='<=' for n in q): take(mine)
                parted.add(h); break
    def sig(n):
        """what a rule asks: the facts behind each name, the tables, the constants it is set apart by"""
        def behind(c,seen=()):
            if c.startswith('true:') or c=='does': return {c}
            return set().union(*(behind(x,seen+(c,)) for d in defs[c] for t in body(d) for x,_no in lit(t) if (x.startswith('true:') or x=='does' or x in dyn) and x not in seen+(c,))) if c in dyn else {c}
        out=[]
        for t in body(n):
            for c,no in lit(t):
                if c in('role',) or c[5:] in turn: continue
                if c=='distinct': out.append(('distinct',tuple(a for a in t[1:] if not _var(a)),no)) ; continue
                out.append((tuple(sorted(behind(c))),no))
        return tuple(sorted(map(str,out)))
    if 'B' in steps:
        uses=collections.defaultdict(list)
        for n in nodes:
            for t in body(n):
                for c,no in lit(t):
                    if c in defs: uses[c].append((n,no))
        bodies=[{c for t in body(n) for c,no in lit(t) if (c in dyn or c.startswith('true:')) and c[5:] not in turn} for n in legal]
        for h,q in defs.items():
            q=[n for n in q if n.raw[0]=='<=']
            if h not in dyn or h in parted or len(q)<2 or any(c==h for n in q for t in body(n) for c,_no in lit(t)): continue
            if len({sig(n) for n in q})<len(q): continue
            if all(any({c for t in body(n) for c,no in lit(t) if (c in dyn or c.startswith('true:')) and c[5:] not in turn}<=b for b in bodies) for n in q): continue      # "some move is possible"
            lits=[{c:no for t in body(n) for c,no in lit(t) if c in defs or c.startswith('true:')} for n in q]
            if any(a[c]!=b[c] for i,a in enumerate(lits) for b in lits[:i] for c in set(a)&set(b)): continue                           # the cases of one rule
            by_rule=[(n,no) for n,no in uses[h] if n not in q]
            if by_rule and all(n.head_kind=='derived' for n,_no in by_rule) and len({_head_name(n.raw) for n,_no in by_rule})==1 and not any(no for _n,no in by_rule): continue
            for n in q: take({n.node_id})
            parted.add(h)
    if 'C' in steps:
        told=[h for h,q in defs.items() if h not in parted and any(asked_moves(n) for n in q)]
        direct={key(a)[0] for n in nodes if v.fluent(n) for a in asked_moves(n)}
        for h in told:
            q=defs[h]; moves_={key(a)[0] for n in q for a in asked_moves(n)}
            eff={n.node_id for n in nodes if v.fluent(n) and any(c==h and not no for t in body(n) for c,no in lit(t))}
            if eff and moves_<=direct and all(key(a)[0] in direct for n in q for a in asked_moves(n)):
                take(eff|{n.node_id for n in q})
    if 'E' in steps:
        def positive(n,deep=True):
            out=set()
            for t in body(n):
                for c,no in lit(t):
                    if no or c in('distinct','role','does') or c[5:] in turn or (c not in dyn and not c.startswith('true:')): continue
                    out.add(c)
                    if deep and len(defs.get(c,()))==1: out|=positive(defs[c][0])
            return out
        ground=lambda n:{(c,no) for t in body(n) if not _variables(t,set()) for c,no in lit(t) if c not in('distinct','role')}
        T=[n for n in nodes if n.head_kind=='terminal']; L=[n for n in nodes if n.head_kind=='goal']
        part=[]
        for n in T:
            a=positive(n) or {('~',c) for c,no in ground(n) if no}
            for q in part:
                if q[0]&a: q[0].update(a); q[1].append(n); break
            else: part.append([set(a),[n]])
        rest=[]
        for n in L:
            neg={('~',c) for c,no in ground(n) if no}; hit=[q for q in part if q[0]&positive(n)] or [q for q in part if q[0]&neg]
            (hit[0][1] if len(hit)==1 else rest).append(n)
        def truth(n):
            """{name: denied} of what a goal rule asks of the whole position; a denied name also denies what it rests on."""
            out={}
            for c in positive(n): out[c]=False
            for c,no in ground(n):
                out[c]=no
                if no:
                    for d in defs.get(c,()):
                        for x in positive(d): out.setdefault(x,True)
            return out
        more=[]
        for n in rest:
            a=truth(n)
            for q in more:
                if all(a[c]==b[c] for b in map(truth,q) for c in set(a)&set(b)): q.append(n); break
            else: more.append([n])
        agree=lambda q,r: all(x[c]==y[c] for x in map(truth,q) for y in map(truth,r) for c in set(x)&set(y))
        for q in list(more):
            fit=[p for p in part if any(n.head_kind=='goal' for n in p[1]) and agree([n for n in p[1] if n.head_kind=='goal'],q)]
            if len(part)==1 and fit: fit[0][1].extend(q); more.remove(q)
        alike=lambda n: _var(n.raw[1][1]) and not any(n.raw[1][1] in _variables(t,set()) for t in body(n) if t[0]!='role') if n.raw[0]=='<=' else False
        for q in list(more):                                         # all are paid alike: a draw is another ending than a win
            d=[n for n in q if alike(n)]
            if d and len(d)<len(q): more.append(d); q[:]=[n for n in q if n not in d]
        for q in [p[1] for p in part]+more: take({n.node_id for n in q})
    if 'H' in steps:
        uses=collections.defaultdict(set)                             # {name: statements that call it}
        for n in nodes:
            for t in body(n):
                for c,_no in lit(t):
                    if c in defs: uses[c].add(n.node_id)
        name_of={n.node_id:h for h,q in defs.items() for n in q}
        parts=lambda h: h in parted or h in dyn and len({k for k,g in enumerate(G) if any(n.node_id in g for n in defs[h])})>1
        boss={h:h for h in defs if not parts(h)}
        for _ in range(8):
            for h in list(boss):
                if boss[h]!=h: continue
                up={name_of.get(i) for i in uses[h]-{n.node_id for n in defs[h]}}
                if len(up)==1 and None not in up:
                    u=next(iter(up))
                    if u in boss and boss[u]!=h:
                        for x in boss:
                            if boss[x]==h: boss[x]=boss[u]
        units=collections.defaultdict(set)
        for h,b in boss.items(): units[b]|={n.node_id for n in defs[h]}
        for _ in range(6):
            where={i:k for k,g in enumerate(G) for i in g}; moved=False
            for h,ids in units.items():
                strong,weak,denied=set(),set(),set()
                for n in nodes:
                    if n.node_id in ids: continue
                    for t in body(n):
                        for c,no in lit(t):
                            if c in defs and defs[c] and defs[c][0].node_id in ids: (denied if no else strong if n.head_kind in('legal','next','terminal','goal') else weak).add(where[n.node_id])
                u=strong|weak|denied
                if not u: continue
                if h in dyn: u=u if len(u)==1 else strong if len(strong)==1 else strong|weak if len(strong|weak)==1 else u
                if len(u)==1:
                    k=next(iter(u)); ok=all(where[i]==k for i in ids)
                else:
                    k=None; ok=any(g==ids for g in G)
                if ok: continue
                for g in G: g-=ids
                if k is None: G.append(set(ids))
                else: G[k]|=ids
                moved=True; where={i:k2 for k2,g in enumerate(G) for i in g}
            if not moved: break
    return [frozenset(g) for g in G if g]


def refine(grouping,nodes):
    """`grouping` with the finer groups, in its candidates too."""
    from lgref.identify.v2 import Candidate
    now=finer(nodes,grouping.groups); info=grouping.info
    grouping.groups,grouping.core=[set(g) for g in now],[set(g) for g in now]
    roles={n.node_id for n in nodes if n.head_kind=='role'}
    info['setup']=frozenset().union(*(g for g in now if g&roles))
    if hasattr(grouping,'candidates'):
        pool,contexts=grouping.candidates[:info['n_pool']],list(grouping.contexts[:info['n_pool_contexts']])
        display=[Candidate(g,(),'display',len(contexts)) for g in now if g!=info['setup']]
        grouping.candidates,grouping.contexts=pool+display,contexts+[[(g,frozenset()) for g in now]]
        info['n_candidates']=len(pool)+len(display)
    return grouping
