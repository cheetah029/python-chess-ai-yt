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
STEPS='SMRTABCEFH'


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
    short={h:next(iter(lit(body(q[0])[0])))[0] for h,q in defs.items() if len(q)==1 and len(body(q[0]))==1 and not isinstance(body(q[0])[0],str) and body(q[0])[0][0]=='true'}
    full=lambda k: k[2]|{short[c] for c in k[2] if c in short}
    for name,const in dict.fromkeys(k[:2] for k in kinds):
        mine=[k for k in kinds if k[:2]==(name,const)]; joined=[{k} for k in mine]
        # the same move, written alike: `step(1)` and `step(2)` are not, a rook's first square and its sweep are
        shape={k:{key(v._head(n)[2]) for n in kinds[k]} for k in mine}
        for a in mine:
            for b in mine:
                if a!=b and shape[a]&shape[b] and (k0:=full(a))<=full(b):
                    x,y=next(q for q in joined if a in q),next(q for q in joined if b in q)
                    if x is not y: joined.remove(y); x|=y
        for q in joined:
            if len(q)>1:
                rules=[n for k in mine if k in q for n in kinds[k]]
                for k in q: del kinds[k]
                kinds[name,const,frozenset().union(*(k[2] for k in q))]=rules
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
        def only(n):
            """the one kind of move a statement is about, or None"""
            if n.node_id in kind_of: return kind_of[n.node_id]
            A=asked_moves(n); hit={k for k in kinds for a in A if fits(a,k)} if A and n.head_kind not in('terminal','goal','sees') else set()
            return next(iter(hit)) if len(hit)==1 else None
        about={n.node_id:only(n) for n in nodes}
        for g in list(G):
            by_kind=collections.defaultdict(list)
            for n in nodes:
                if n.node_id in g and about[n.node_id] is not None: by_kind[about[n.node_id]].append(n.node_id)
            if len(by_kind)<2: continue
            for k,ids in by_kind.items():
                home=next((x for x in G if any(kind_of.get(i)==k for i in x)),None)
                if home is None or home is g: take(ids)
                else:
                    g-=set(ids); home|=set(ids)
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
    if 'T' in steps and turn:
        pas=set().union(*(p for p,_i,_m in names.values())) if names else {n.node_id for n in nodes if v.fluent(n) in turn}
        home=max(G,key=lambda g:len(g&pas)) if pas else None
        if home is not None and sum(len(g&pas)==len(home&pas) for g in G)>1 and not names: home=None
        nothing=[n for n in nodes if n.head_kind=='legal' and isinstance(v._head(n)[2],str) and not _var(v._head(n)[2]) and v._head(n)[2] not in E]
        waits={(v._head(n)[2],()) for n in nothing if (n.node_id in set().union(*(i for _p,i,_m in names.values())) if names else any(c[5:] in turn for t in body(n) for c,_no in lit(t)))}
        if home is not None and waits:
            go={n.node_id for n in nothing if (v._head(n)[2],()) in waits}
            go|={n.node_id for n in nodes if v.fluent(n) and v.only_keeps(n.raw) and asked_moves(n) and {key(a) for a in asked_moves(n)}<=waits and len(next(g for g in G if n.node_id in g))==1}
            for g in G:
                if g is not home: g-=go
            home|=go
    if 'T' in steps and not names and not turn:                                       # no turn: the stages of the game, with who has nothing to do in them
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
        def read_by_move(h,moves_):
            """something about one of these moves reads the table `h`, itself or through definitions"""
            seen,todo={h},[h]
            while todo:
                c=todo.pop()
                for n in nodes:
                    if any(x==c for t in body(n) for x,_no in lit(t)):
                        m=[key(a)[0] for a in asked_moves(n)]+([key(v._head(n)[2])[0]] if n.node_id in kind_of else [])
                        if set(m)&moves_: return True
                        if n.head_kind=='derived' and (x:=_head_name(n.raw)) not in seen: seen.add(x); todo.append(x)
            return False
        placed={a for n in inits if isinstance(n.raw[1],tuple) for a in n.raw[1][1:] if isinstance(a,str)}-roles
        for h,q in defs.items():
            heads=[n.raw[1] if n.raw[0]=='<=' else n.raw for n in q]
            if any(isinstance(x,str) for x in heads): continue
            if any(asked_moves(n) for n in q): continue                           # what a move changes: with that move
            fit=[]
            for k in range(1,min(map(len,heads))):
                val=[x[k] for x in heads]; consts=list(dict.fromkeys(c for c in val if not _var(c)))
                if any(isinstance(c,tuple) or num(c) for c in val) or set(consts)<=roles or len(consts)<2: continue
                ruled=any(n.raw[0]=='<=' for n in q)
                if not ruled and not (set(consts)<=set(K) and read_by_move(h,{k0[0] for k0 in kinds for _i,c in k0[1] if c in consts})): continue
                # kinds of things that stand on the board, or kinds of moves; a direction or a name in a list of choices is neither
                if len({c for c in consts if c in placed or c in K})<2: continue
                by_c={c:frozenset(tuple(sorted({x for t in body(n) for x,_no in lit(t)})) for n,x0 in zip(q,val) if x0==c) for c in consts}
                if ruled and 2*len(set(by_c.values()))<=len(by_c): continue           # a list told alike, such as prices
                fit.append(((sum(c in K for c in consts)/len(consts),len(consts)),val,consts))
            fit.sort(key=lambda x:x[0],reverse=True)
            if not fit or len(fit)>1 and fit[0][0]==fit[1][0]: continue               # no such place among the arguments, or two alike
            _score,val,consts=fit[0]
            for c in consts:
                mine={n.node_id for n,x in zip(q,val) if x==c}; home=[g for g in G if g&K.get(c,set())]
                if c in K and len(home)==1:
                    for g in G:
                        if g is not home[0]: g-=mine
                    home[0]|=mine
                elif any(n.raw[0]=='<=' for n in q): take(mine)
            parted.add(h)
    rests={h:set() for h in dyn}                                    # {name: the facts behind it, and the constants it tells things apart by}
    while True:
        more=False
        for h in dyn:
            now=set()
            for d in defs[h]:
                for t in body(d):
                    if isinstance(t,tuple) and t[0]=='distinct': now|={('not',x) for x in t[1:] if not _var(x)}
                    for x,_no in lit(t):
                        if x.startswith('true:') or x=='does': now.add(x)
                        elif x in dyn: now|=rests[x]
            if not now<=rests[h]: rests[h]|=now; more=True
        if not more: break

    def sig(n):
        """What a rule rests on: the facts behind each condition, whether it is denied, and the constants things are told apart by. Tables do not count: a
        row, a column and a diagonal rest on the same cells."""
        behind=lambda c: {c} if c.startswith('true:') or c=='does' else rests[c]
        out=set()
        for t in body(n):
            for c,no in lit(t):
                if c[5:] in turn: continue
                if c=='distinct': out|={('not',x) for x in t[1:] if not _var(x)}
                elif c.startswith('true:') or c=='does' or c in dyn:
                    f=behind(c); out|={x for x in f if isinstance(x,tuple)}; out.add((frozenset(x for x in f if isinstance(x,str)),no))
        return frozenset(out)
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
            if any(_var(a)!=_var(b) for n in q for m in q for a,b in zip(n.raw[1][1:],m.raw[1][1:])): continue                 # the first step of a rule and its next ones
            if all(any({c for t in body(n) for c,no in lit(t) if (c in dyn or c.startswith('true:')) and c[5:] not in turn}<=b for b in bodies) for n in q): continue      # "some move is possible"
            lits=[{c:no for t in body(n) for c,no in lit(t) if c in defs or c.startswith('true:')} for n in q]
            if all(any(a[c]!=b[c] for b in lits if b is not a for c in set(a)&set(b)) for a in lits): continue                           # the cases of one rule
            by_rule=[(n,no) for n,no in uses[h] if n not in q]
            # it decides something by itself: a rule about moves, effects or endings asks that it holds
            if not any(n.head_kind=='fluent_write' or not no and n.head_kind in('legal','terminal','goal') for n,no in by_rule): continue
            # a mere name for "this or that" in a permission, such as a line of sight, is one condition
            if all(len(body(n))==1 for n in q) and not any(n.head_kind in('fluent_write','terminal','goal') for n,_no in by_rule): continue
            for n in q: take({n.node_id})
            parted.add(h)
    if 'C' in steps:
        told=[h for h,q in defs.items() if h not in parted and any(asked_moves(n) for n in q)]
        def rests_on(n,h):
            """whether a rule reads the name `h`, itself or through definitions; "unless `h`" makes `h` the special case, not what it rests on"""
            seen,todo=set(),[n]
            while todo:
                for t in body(todo.pop()):
                    for c,no in lit(t):
                        if c==h and not no: return True
                        if c==h: continue
                        if c in defs and c not in seen: seen.add(c); todo+=defs[c]
            return False
        for h in told:
            # where all that a move does rests on `h`, such as the square it reaches, `h` is the move itself and no separate effect
            direct={key(a)[0] for n in nodes if v.fluent(n) and asked_moves(n) and not rests_on(n,h) for a in asked_moves(n)}
            q=defs[h]; moves_={key(a)[0] for n in q for a in asked_moves(n)}
            eff={n.node_id for n in nodes if v.fluent(n) and any(c==h and not no for t in body(n) for c,no in lit(t))}
            if eff and moves_<=direct and all(key(a)[0] in direct for n in q for a in asked_moves(n)):
                take(eff|{n.node_id for n in q})
    if 'E' in steps:
        def positive(n,several=False,seen=()):
            """What a rule asks to hold, through definitions; with `several`, of a name with several rules what each of them asks:
            that compares two ways to end, a row and a diagonal, while a payoff does not belong to an ending for a fact far below both. Tables count only where the rule asks
            nothing of the position: who plays against whom is no reason why a game ends."""
            out=set()
            for t in body(n):
                for c,no in lit(t):
                    if no or c in('distinct','role','does') or c[5:] in turn: continue
                    out.add(c); d=[x for x in defs.get(c,()) if not any(y==c for t2 in body(x) for y,_no in lit(t2))]          # not its own next steps
                    if d and c not in seen and c not in parted and (several or len(defs[c])==1): out|=set.intersection(*(positive(x,several,(*seen,c)) for x in d))
            return {c for c in out if c in dyn or c.startswith('true:')} or out
        ground=lambda n:{(c,no) for t in body(n) if not _variables(t,set()) for c,no in lit(t) if c not in('distinct','role')}
        # "the player to move cannot move": a denial about one player, where nothing else says why the game ends
        denial=lambda n:{('~',c) for t in body(n) for c,no in lit(t) if no and (c in dyn or c.startswith('true:')) and c[5:] not in turn}
        T=[n for n in nodes if n.head_kind=='terminal']; L=[n for n in nodes if n.head_kind=='goal']
        part=[]
        for n in T:
            a=positive(n,True) or {('~',c) for c,no in ground(n) if no} or denial(n)
            for q in part:
                if q[0]&a: q[0].update(a); q[1].append(n); break
            else: part.append([set(a),[n]])
        ways=[h for h in defs if h in parted and any(c==h and not no for n in T for t in body(n) for c,no in lit(t))]     # one name for several ways to end
        for h in ways:
            for n in defs[h]:
                if (a:=positive(n)) and not any(q[0]&a for q in part): part.append([a,[n]])
        rest=[]
        for n in L:
            neg={('~',c) for c,no in ground(n) if no}|denial(n); mine=positive(n)            # the ending that shares most of what it asks
            share=[(len(q[0]&mine),len(q[0]&neg)) for q in part]; best=max(share,default=(0,0))
            (part[share.index(best)][1] if best!=(0,0) and share.count(best)==1 else rest).append(n)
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
    if 'F' in steps:                                                      # a fact that only one way to end reads is kept for it: a count that is paid, positions that may not come back
        where={i:k for k,g in enumerate(G) for i in g}; facts=collections.defaultdict(set)
        for n in nodes:
            if v.fluent(n): facts[v.fluent(n)].add(n.node_id)
        ends={n.node_id for n in nodes if n.head_kind in('terminal','goal')}
        for f,own in facts.items():
            if f in turn: continue
            readers,todo=set(),['true:'+f]; through=set()
            while todo:
                c=todo.pop()
                for n in nodes:
                    if n.node_id in own or not any(x==c for t in body(n) for x,_no in lit(t)): continue
                    if n.head_kind=='derived':
                        if (h:=_head_name(n.raw)) not in through: through.add(h); todo.append(h)
                        if h in parted: readers.add(n.node_id)
                    else: readers.add(n.node_id)
            if readers and readers<=ends and len({where[i] for i in readers})==1 and not any(asked_moves(by[i]) and by[i].node_id in kind_of for i in own):
                k=where[next(iter(readers))]
                for g in G: g-=own
                G[k]|=own; where={i:k2 for k2,g in enumerate(G) for i in g}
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
        unit_of={h:b for h,b in boss.items()}; asked_by=collections.defaultdict(set)
        for n in nodes:
            for t in body(n):
                for c,no in lit(t):
                    b=unit_of.get(c)
                    if b is not None and n.node_id not in units[b]: asked_by[b].add((n.node_id,2 if no else 0 if n.head_kind in('legal','fluent_write','terminal','goal') else 1))
        for _ in range(6):
            where={i:k for k,g in enumerate(G) for i in g}; moved=False
            for h,ids in units.items():
                strong,weak,denied=set(),set(),set()
                for i,how in asked_by[h]: (denied if how==2 else strong if how==0 else weak).add(where[i])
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


def read_inside(forms):
    """(`forms` with every name that has one rule and one use, as a condition of a rule, replaced by what it says; {position of such a rule: position
    of the rule it is read in}). A condition under a name of its own says the same as the condition."""
    forms,inside=list(forms),{}
    while True:
        defs,uses=collections.defaultdict(list),collections.defaultdict(list)
        for i,f in enumerate(forms):
            if i in inside: continue
            h=f[1] if f[0]=='<=' else f; defs[h if isinstance(h,str) else h[0]].append(i)
        for i,f in enumerate(forms):
            if i in inside or f[0]!='<=': continue
            for k,t in enumerate(f[2:],2):
                for c,_no in lit(t): uses[c].append((i,k,t if isinstance(t,str) else t[0]))
        for name,d in defs.items():
            if len(d)!=1 or len(uses[name])!=1 or name in('legal','next','goal','terminal','sees','init','role'): continue
            i,(j,k,direct)=d[0],uses[name][0]; f,g=forms[i],forms[j]
            if f[0]!='<=' or i==j or direct!=name or any(t[0]=='or' for t in f[2:] if isinstance(t,tuple)): continue
            head,call=f[1],g[k]
            have=() if isinstance(head,str) else head[1:]; want=() if isinstance(call,str) else call[1:]
            if len(have)!=len(want) or len(set(map(str,have)))!=len(have) or not all(_var(x) for x in have): continue
            m=dict(zip(have,want))
            def put(t):
                if isinstance(t,tuple): return tuple(put(x) for x in t)
                return (m[t] if t in m else t+'_in%d'%i) if _var(t) else t
            forms[j]=g[:k]+tuple(put(t) for t in f[2:])+g[k+1:]; inside[i]=j
            break
        else: return forms,inside


def read_in(nodes,groups):
    """`finer` on the rules as `read_inside` gives them; each name read inside goes with its rule."""
    view,aside=v.understood([n.raw for n in nodes],[n.node_id for n in nodes]); aside=set(aside)        # `after(F, P, M)` and names for `true` and `does`
    said={n.node_id:n.raw for n in view}; mine=[n for n in nodes if n.node_id not in aside]
    now=_read_in(mine,[said.get(n.node_id,n.raw) for n in mine],[frozenset(i for i in g if i not in aside) for g in groups])
    now,left=[set(g) for g in now],[n for n in nodes if n.node_id in aside]
    callers=collections.defaultdict(set)
    for n in nodes:
        for t in body(n):
            for c,_no in lit(t): callers[c].add(n.node_id)
    while left:                                                          # a name goes with the one rule or group that uses it
        todo=[]
        for n in left:
            h=_head_name(n.raw); users=callers[h]-{n.node_id}; home=[g for g in now if g&users]
            if not users<=set().union(*now,set()) : todo.append(n); continue
            if len(home)==1: home[0].add(n.node_id)
            else: todo.append(n)
        if len(todo)==len(left): break
        left=todo
    rest=[q for q in (frozenset(n.node_id for n in left if n.node_id in g) for g in groups) if q]
    return [frozenset(g) for g in now]+list(dict.fromkeys(rest))


def _read_in(nodes,forms,groups):
    read,inside=read_inside(forms)
    kept=[i for i in range(len(nodes)) if i not in inside]; ids=[nodes[i].node_id for i in kept]
    view=v.named_nodes([read[i] for i in kept],ids); mine=set(ids)
    now=[set(g) for g in finer(view,[q for q in (frozenset(i for i in g if i in mine) for g in groups) if q])]; where={i:g for g in now for i in g}
    for i in inside:
        k=i
        while k in inside: k=inside[k]
        where[nodes[k].node_id].add(nodes[i].node_id)
    return [frozenset(g) for g in now]


def covers(a,b):
    """Whether the rule `b` says nothing that `a` does not: with some values for a's variables, a's head is b's head and every condition of a is one of
    b's. Then `b` only repeats `a`, for fewer cases."""
    conditions=list(a[2:]) if a[0]=='<=' else []; there=list(b[2:]) if b[0]=='<=' else []
    def match(x,y,m):
        if _var(x):
            if x in m: return m if m[x]==y else None
            return {**m,x:y}
        if isinstance(x,str) or isinstance(y,str): return m if x==y else None
        if len(x)!=len(y): return None
        for p,q in zip(x,y):
            m=match(p,q,m)
            if m is None: return None
        return m
    def rest(k,m):
        if k==len(conditions): return True
        return any((n:=match(conditions[k],t,m)) is not None and rest(k+1,n) for t in there)
    conditions.sort(key=lambda t:-len(str(t)))
    m=match(a[1] if a[0]=='<=' else a,b[1] if b[0]=='<=' else b,{})
    return m is not None and rest(0,m)


def _bind(x,y,m):
    """`m` with the variables of `x` bound so that x is y, or None; the variables of `y` are left as they are."""
    if _var(x): return (m if m[x]==y else None) if x in m else {**m,x:y}
    if isinstance(x,str) or isinstance(y,str): return m if x==y else None
    if len(x)!=len(y): return None
    for p,q in zip(x,y):
        if (m:=_bind(p,q,m)) is None: return None
    return m


def _unknown(x): return isinstance(x,str) and x.startswith('!')


def _still(x):
    """`x` with its variables as unknown but fixed things, so that they are never mixed up with a variable whose value is still sought."""
    return tuple(map(_still,x)) if isinstance(x,tuple) else '!'+x if _var(x) else x


def _meet(head,call):
    """The values under which a rule with this head may give `call`, which holds unknown things; None if it never does."""
    m={}
    for p,q in zip(head,call):
        if _var(p):
            if p in m and m[p]!=q and not(_unknown(m[p]) or _unknown(q) or isinstance(q,tuple)): return None
            m.setdefault(p,q)
        elif isinstance(p,str) and isinstance(q,str):
            if p!=q and not _unknown(q): return None
        elif isinstance(p,tuple) and isinstance(q,str) and not _unknown(q): return None
    return m


class Follows(object):
    """Whether a condition follows from others through the definitions: no living queen, so no living royal queen. Names that are told through
    themselves are not looked into. It may miss what follows; what it says does follow."""

    def __init__(self,forms):
        self.defs=collections.defaultdict(list); self.k=0
        for f in forms:
            h=f[1] if f[0]=='<=' else f; self.defs[h if isinstance(h,str) else h[0]].append((h,f[2:] if f[0]=='<=' else ()))
        calls={n:{c for _h,b in d for t in b for c,_no in lit(t)} for n,d in self.defs.items()}
        def loops(n):
            seen,todo=set(),[n]
            while todo:
                for c in calls.get(todo.pop(),()):
                    if c==n: return True
                    if c not in seen: seen.add(c); todo.append(c)
            return False
        self.says={}                                                          # {name: what some rule of it asks, through definitions}
        for n in self.defs:
            seen,todo=set(),[n]
            while todo:
                for c in calls.get(todo.pop(),()):
                    if c not in seen: seen.add(c); todo.append(c)
            self.says[n]=seen
        self.open={n for n in self.defs if n not in('legal','next','init','goal','terminal','sees','role') and not loops(n)}

    def fresh(self,x):
        self.k+=1; k=self.k
        go=lambda y: tuple(map(go,y)) if isinstance(y,tuple) else '%s_w%d'%(y,k) if _var(y) else y
        return go(x)

    def given(self,have,want,m,seen=frozenset()):
        """The ways (values of the variables in `want`) in which all of `want` follow from the conditions `have`, which hold no variables."""
        if not want: yield m; return
        for n in self.one(have,want[0],m,seen): yield from self.given(have,want[1:],n,seen)

    def holds(self,have,want,seen): return next(self.given(have,want,{},seen),None) is not None

    def one(self,have,y,m,seen):
        for t in have:
            if (n:=_bind(y,t,m)) is not None: yield n
        y=_put(y,m)
        if isinstance(y,str) or y[0] in('or','and','distinct') or _variables(y,set()): return      # a value still sought: only as it is written
        if y[0]=='not':                                                       # ~z follows from ~w where w follows from z
            if any(isinstance(t,tuple) and t[0]=='not' and isinstance(t[1],tuple) and self.holds([y[1]],[t[1]],seen) for t in have): yield m; return
        if y[0] in self.open:                            # by one of its own rules
            for d in self.defs[y[0]]:
                head,rest=self.fresh(d)
                if (n:=_bind(head,y,{})) is not None and self.holds(have,[_put(t,n) for t in rest],seen): yield m; return
        want={lit(y)[0][0]}|self.says.get(y[0],set())
        for t in have:                                                        # or from every rule of a name that holds: open the first that may
            if isinstance(t,tuple) and t[0] in self.open and t not in seen and want&self.says[t[0]]:      # help; the others follow in turn
                ways=[]
                for d in self.defs[t[0]]:
                    head,rest=self.fresh(d)
                    if (n:=_meet(head,t)) is not None: ways.append([_still(_put(x,n)) for x in rest])
                if ways and all(self.holds(have+w,[y],seen|{t}) for w in ways): yield m
                return

    def repeats(self,a,b):
        """Whether the rule `b` says nothing that `a` does not, through the definitions."""
        if a[0]!='<=' or b[0]!='<=': return False
        b=_still(b); m=_bind(a[1],b[1],{})
        if m is None: return False
        sure=lambda t: isinstance(t,tuple) and t[0]!='not' and t[0] not in self.open           # found only as it is written, or behind a name
        there={(c,no) for t in b[2:] for c,no in lit(t)}; behind={x for c,_no in there for x in self.says.get(c,())}
        if any(sure(t) and (lit(t)[0] not in there) and lit(t)[0][0] not in behind for t in a[2:]): return False
        return next(self.given(list(b[2:]),sorted(a[2:],key=lambda t:not sure(t)),m),None) is not None


def _put(x,m):
    if isinstance(x,tuple): return tuple(_put(y,m) for y in x)
    return m.get(x,x)


def plain_logic(forms):
    """(`forms` without what is said twice, {position of a statement left out: position of the one it repeats, or None}), by logic alone (the user,
    2027-01-01: a redundant condition never makes a group). Left out: a condition written twice, one that always holds, a rule that can never
    apply, a rule that another one covers, and one of two rules that are alike but for a condition and its opposite (the other loses it)."""
    forms,gone=list(forms),{}; facts={f for f in forms if f[0]!='<='}; deny=lambda t: t[1] if isinstance(t,tuple) and t[0]=='not' else ('not',t)
    def alive(): return [i for i in range(len(forms)) if i not in gone]
    while True:
        before=(list(forms),dict(gone)); defs=collections.defaultdict(list)
        for i in alive(): h=forms[i][1] if forms[i][0]=='<=' else forms[i]; defs[h if isinstance(h,str) else h[0]].append(i)
        ground=lambda t: isinstance(t,tuple) and not _variables(t,set())
        def truth(t):
            """True or False if the rules settle it without the state, else None"""
            if isinstance(t,tuple) and t[0]=='not': x=truth(t[1]); return None if x is None else not x
            if not ground(t) or t[0] in('true','does','distinct','legal','next','init','goal','terminal','or','and','knows'): return None
            if t in facts: return True
            d=defs.get(t[0],[])
            if len(t)==1 and d and all(forms[i][0]=='<=' and len(forms[i])>2 for i in d):        # a name without arguments
                v_=[[truth(x) for x in forms[i][2:]] for i in d]
                if any(all(x is True for x in q) for q in v_): return True
                if all(any(x is False for x in q) for q in v_): return False
            if t[0]=='role': return False
            return None
        for i in alive():
            f=forms[i]
            if f[0]!='<=': continue
            body_=list(dict.fromkeys(f[2:])); known=[truth(t) for t in body_]; name=f[1] if isinstance(f[1],str) else f[1][0]
            if any(x is False for x in known) or any(deny(t) in body_ for t in body_):
                other=[k for k in defs[name] if k!=i and k not in gone]
                near=[k for k in other if set(forms[k][2:] if forms[k][0]=='<=' else ())<=set(body_)]
                gone[i]=near[0] if near else other[0] if other else None
                if gone[i] is None: del gone[i]                                   # the only rule of its name stays: it says that this never holds
                continue
            body_=[t for t,x in zip(body_,known) if x is not True] or body_[:1]
            forms[i]=f[:2]+tuple(body_)
        for name,q in defs.items():
            q=[i for i in q if i not in gone and forms[i][0]=='<=']
            for i in q:
                for k in q:
                    if i==k or i in gone or k in gone: continue
                    if covers(forms[k],forms[i]) and not covers(forms[i],forms[k]): gone[i]=k; continue
                    if forms[i][1]==forms[k][1] and len(forms[i])==len(forms[k])>3 and i>k:
                        a,b=set(forms[i][2:]),set(forms[k][2:]); x,y=a-b,b-a
                        if len(x)==len(y)==1 and deny(next(iter(x)))==next(iter(y)) and not _variables(next(iter(x)),set()):
                            forms[k]=forms[k][:2]+tuple(t for t in forms[k][2:] if t not in y); gone[i]=k
        if (forms,gone)==before:                                              # nothing left to see at a glance: what follows through definitions
            knows=Follows([forms[i] for i in alive()])
            for name,q in defs.items():
                q=[i for i in q if i not in gone and forms[i][0]=='<=']
                for i in q:
                    for k in q:
                        if i!=k and i not in gone and k not in gone and knows.repeats(forms[k],forms[i]) and not knows.repeats(forms[i],forms[k]): gone[i]=k
            if (forms,gone)==before: return forms,gone


def show(grouping,now,setup):
    """`grouping` with the groups `now`, in its candidates too; `setup`: statements whose groups are no candidates."""
    from lgref.identify.v2 import Candidate
    info=grouping.info; grouping.groups,grouping.core=[set(g) for g in now],[set(g) for g in now]
    info['setup']=frozenset().union(*(g for g in now if g&setup))
    if hasattr(grouping,'candidates'):
        pool,contexts=grouping.candidates[:info['n_pool']],list(grouping.contexts[:info['n_pool_contexts']])
        display=[Candidate(frozenset(g),(),'display',len(contexts)) for g in now if frozenset(g)!=info['setup']]
        grouping.candidates,grouping.contexts=pool+display,contexts+[[(frozenset(g),frozenset()) for g in now]]
        info['n_candidates']=len(pool)+len(display)
    return grouping


def refine(grouping,nodes):
    """`grouping` with the finer groups."""
    return show(grouping,read_in(nodes,grouping.groups),{n.node_id for n in nodes if n.head_kind=='role'})


def partition(grouping,nodes):
    """Every statement in exactly one group (the user, 2027-01-01). One that is shown in several is needed equally there: it is a group of its own, together
    with the others shown in the same groups."""
    now=[set(g) for g in grouping.groups]; several=collections.defaultdict(set)
    for n in nodes:
        k=tuple(i for i,g in enumerate(now) if n.node_id in g)
        if len(k)>1: several[k].add(n.node_id)
    for ids in several.values():
        for g in now: g-=ids
    return show(grouping,[g for g in now if g]+list(several.values()),{n.node_id for n in nodes if n.head_kind=='role'})
