"""merge_rewordings.py OUT OLD GAMES...: inv_<g>.json for the scorer from the parts of one game, each row with the commit it was made at. For a (method, rewording)
the part made at the newest commit wins (at one commit the later in this list): the older versions' first runs, repaired games (inv_older_*), a whole run of
stream.sh (inv_*, kept as invrun_*), V2.3's own (inv23_*, or in parts, inv23_GAME_1 to 4), the four rewordings read back (inv4_*), repaired cells (invfix_*, invfix2_*). The older
versions' first runs (OLD/inv_*, without the rows then labelled lgref_v23, which are round 12k's: they are renamed). Counts only, no score is printed."""
import json,glob,os,subprocess,sys,functools
@functools.lru_cache(None)
def made(commit):
    got=subprocess.run(['git','show','-s','--format=%ct',commit],capture_output=True,text=True)
    if got.returncode or not got.stdout.strip(): raise SystemExit('a record was made at %r, which is no commit of this repository without edits'%commit)
    return int(got.stdout)
out,old=sys.argv[1],sys.argv[2]
for g in sys.argv[3:]:
    rows={};used=[]
    parts=[(p,None) for p in (os.path.join(old,'inv_%s.json'%g),) if os.path.exists(p) and not glob.glob(os.path.join(out,'inv_older_%s_*.json'%g))]
    whole=os.path.join(out,'inv_%s.json'%g)                # what stream.sh writes itself, if not told another name; not this script's own result
    if os.path.exists(whole):
        if 'parts' not in json.load(open(whole)): os.rename(whole,os.path.join(out,'invrun_%s_%d.json'%(g,len(glob.glob(os.path.join(out,'invrun_%s_*.json'%g))))))
    for stem in ('inv_older_%s_*','invrun_%s_*','inv23_%s','inv23_%s_?','inv4_%s_*','invfix_%s_*','invfix2_%s_*'): parts+=[(p,stem) for p in sorted(glob.glob(os.path.join(out,stem%g+'.json')))]
    when={}
    for n,(p,stem) in enumerate(parts):
        d=json.load(open(p));used.append(os.path.relpath(p,out));new={}
        for r in d['rows']:
            m=r['method']
            if stem is None and m in('lgref_v23','random_matched_v23'): m='lgref_v23_c3f12k' if m=='lgref_v23' else None
            if m: new.setdefault((m,r['rewrite']),[]).append(dict(r,method=m,commit=r.get('commit') or d['commit']))
        for k,rs in new.items():
            at=max(made(r['commit']) for r in rs),n
            if k not in when or at>when[k]: when[k],rows[k]=at,rs
    json.dump({'rows':[r for k in sorted(rows) for r in rows[k]],'parts':used,'commit':None},open(os.path.join(out,'inv_%s.json'%g),'w'))
    print(g,len(rows),'method-rewording pairs from',len(used),'parts')
