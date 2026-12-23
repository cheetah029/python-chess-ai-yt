"""check.py GAME.gdl [GAME.key.json]: numbers the statements, checks the game plays, checks the key."""
import json, random, sys
R='/Users/ag/Code/python-chess-ai-yt'; sys.path[:0]=[R,R+'/src']
from ggp.infix import parse_infix
from lgref.bench import wellformed
text=open(sys.argv[1]).read(); forms=parse_infix(text)
lines=[l for l in text.splitlines() if l.strip() and not l.strip().startswith((';','%'))]
if len(sys.argv)==2:
    for i,f in enumerate(forms): print(i, lines[i] if len(lines)==len(forms) else f)
print('statements:',len(forms),'(one per line: %s)'%(len(lines)==len(forms)))
ends=[]
states,_=wellformed.walk(text,games=30,seed=1,max_plies=400,on_game=lambda i,e,m: ends.append((e,m)))
bad=wellformed.check(text,states); print('30 random games ended:',sorted({e for e,_ in ends}),'longest',max(m for _,m in ends),'| problems:',bad[:3] or 'none')
ok=not bad and {e for e,_ in ends}=={'terminal'}
if len(sys.argv)==3:
    key=json.load(open(sys.argv[2])); used={i for v in key.values() for i in v}
    missing=sorted(set(range(len(forms)))-used); extra=sorted(used-set(range(len(forms))))
    print('rules in key:',len(key),'missing statements:',missing,'unknown numbers:',extra); ok=ok and not missing and not extra
print('OK' if ok else 'NOT OK')
