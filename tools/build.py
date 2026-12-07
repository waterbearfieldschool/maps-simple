import json, math, glob, os, sys
DL=sys.argv[1]; OUT=sys.argv[2]
S,W,N,E = 42.3950,-71.3370,42.4160,-71.3030
FARM=tuple(float(x) for x in sys.argv[3].split(','))
def inb(p,m=0.0015): return S-m<=p[0]<=N+m and W-m<=p[1]<=E+m
def hav(a,b):
    R=6371000; p1,p2=math.radians(a[0]),math.radians(b[0]); dl=math.radians(b[1]-a[1]); dp=p2-p1
    h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2; return 2*R*math.asin(math.sqrt(h))
def length(g): return sum(hav(g[i],g[i+1]) for i in range(len(g)-1))
def r6(g): return [[round(p[0],6),round(p[1],6)] for p in g]
T=json.load(open(f"{DL}/trails.json"))['elements']
R=json.load(open(f"{DL}/roads.json"))['elements']
# --- relations from OSM API ---
rels=[]
for f in glob.glob(f"{DL}/rel/*.json"):
    els=json.load(open(f))['elements']
    nodes={e['id']:(e['lat'],e['lon']) for e in els if e['type']=='node'}
    ways={e['id']:[nodes[n] for n in e['nodes'] if n in nodes] for e in els if e['type']=='way'}
    rid=int(os.path.basename(f)[:-5])
    rel=[e for e in els if e['type']=='relation' and e['id']==rid][0]
    rels.append((rel,ways))
def assemble(segs):
    segs=[list(s) for s in segs if len(s)>1]; rings=[]
    while segs:
        ring=segs.pop(0)
        changed=True
        while ring[0]!=ring[-1] and changed:
            changed=False
            for i,s in enumerate(segs):
                if s[0]==ring[-1]: ring+=s[1:]
                elif s[-1]==ring[-1]: ring+=s[::-1][1:]
                elif s[-1]==ring[0]: ring=s[:-1]+ring
                elif s[0]==ring[0]: ring=s[::-1][:-1]+ring
                else: continue
                segs.pop(i); changed=True; break
        rings.append(ring)
    return rings
def pip(p,ring):
    y,x=p; c=False; j=len(ring)-1
    for i in range(len(ring)):
        yi,xi=ring[i]; yj,xj=ring[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: c=not c
        j=i
    return c
# --- lands ---
lands=[]
def addland(tags,outer,inner,oid):
    name=tags.get('name')
    if not name or not any(inb(p,0) for r in outer for p in r): return
    lands.append(dict(id=oid,name=name,owner=tags.get('owner') or tags.get('operator') or '',access=tags.get('access',''),
        outer=outer,inner=inner))
for e in T:
    t=e.get('tags',{})
    if e['type']=='way' and (t.get('leisure') in('nature_reserve','park') or t.get('boundary')=='protected_area'):
        g=[(p['lat'],p['lon']) for p in e['geometry']]
        addland(t,[g],[],f"w{e['id']}")
hiking=[]
for rel,ways in rels:
    t=rel['tags']
    if t.get('route')=='hiking':
        hiking.append((t,[ways[m['ref']] for m in rel['members'] if m['type']=='way' and m['ref'] in ways]))
        continue
    outer=assemble([ways[m['ref']] for m in rel['members'] if m['type']=='way' and m['ref'] in ways and m['role']!='inner'])
    inner=assemble([ways[m['ref']] for m in rel['members'] if m['type']=='way' and m['ref'] in ways and m['role']=='inner'])
    addland(t,outer,inner,f"r{rel['id']}")
def inland(p,L): return any(pip(p,r) for r in L['outer']) and not any(pip(p,r) for r in L['inner'])
# --- trails ---
trails=[]
for e in T:
    t=e.get('tags',{}); h=t.get('highway')
    if h not in('path','footway','track','bridleway','steps','cycleway'): continue
    if t.get('footway') in('sidewalk','crossing') or t.get('path')=='crossing': continue
    g=[(p['lat'],p['lon']) for p in e['geometry']]
    if not any(inb(p) for p in g): continue
    a=t.get('access',''); f=t.get('foot','')
    if 'customers' in (a,f): k='member'
    elif a in('no','private') or f in('no','private'): k='closed'
    elif h=='track': k='track'
    else: k='trail'
    trails.append(dict(id=e['id'],k=k,name=t.get('name',''),hw=h,surf=t.get('surface',''),g=g,len=length(g)))
# pre-pass: trails mostly inside a paid-admission sanctuary count as member trails
PAID={'Drumlin Farm Wildlife Sanctuary'}
for tr in trails:
    if tr['k'] not in('trail','track'): continue
    inn=tot=0.0
    for i in range(len(tr['g'])-1):
        a,b=tr['g'][i],tr['g'][i+1]; mid=((a[0]+b[0])/2,(a[1]+b[1])/2); d=hav(a,b); tot+=d
        if any(inland(mid,L) for L in lands if L['name'] in PAID): inn+=d
    if tot and inn/tot>0.5: tr['k']='member'
# land membership per trail segment
for L in lands:
    L['m']=0.0; L['mm']=0.0; L['n']=set()
for tr in trails:
    tr['land']=''
    best={}
    for i in range(len(tr['g'])-1):
        a,b=tr['g'][i],tr['g'][i+1]; mid=((a[0]+b[0])/2,(a[1]+b[1])/2); d=hav(a,b)
        for L in lands:
            if inland(mid,L):
                if tr['k']=='member': L['mm']+=d
                elif tr['k']!='closed': L['m']+=d
                best[L['name']]=best.get(L['name'],0)+d
                if tr['name']: L['n'].add(tr['name'])
    if best: tr['land']=max(best,key=best.get)
# Bay Circuit Trail segments in view
bct=[]
for t,ws in hiking:
    nm=t.get('name','')
    if 'Bay Circuit' in nm or 'BCT' in nm:
        for g in ws:
            if any(inb(p) for p in g): bct.append(g)
others=[(t.get('name'),sum(1 for g in ws if any(inb(p) for p in g))) for t,ws in hiking]
print('hiking routes in view:',others)
# farm distance
for L in lands:
    pts=[p for r in L['outer'] for p in r]
    L['d']=0 if inland(FARM,L) else min(hav(FARM,p) for p in pts)
    la=[p[0] for p in pts]; lo=[p[1] for p in pts]
    L['bb']=[[min(la),min(lo)],[max(la),max(lo)]]
lands=[L for L in lands if L['m']+L['mm']>30 or L['d']<400]
lands.sort(key=lambda L:L['d'])
# roads
roads={}
for e in R:
    t=e['tags']; nm=t.get('name')
    if not nm or e['type']!='way': continue
    g=[(p['lat'],p['lon']) for p in e['geometry']]
    roads.setdefault(nm,{'k':t.get('highway') or t.get('railway') or t.get('natural'),'segs':[]})['segs'].append(g)
labels=[]
for nm,r in roads.items():
    if r['k']=='water': continue
    # longest segment inside bbox; label at its middle
    best=None
    for g in r['segs']:
        gi=[p for p in g if inb(p,-0.0008)]
        if len(gi)>1 and (best is None or length(gi)>length(best)): best=gi
    if not best or length(best)<250: continue
    L=length(best); acc=0; fr=0.22 if r['k']=='rail' else 0.5
    for i in range(len(best)-1):
        d=hav(best[i],best[i+1])
        if acc+d>=L*fr:
            a,b=best[i],best[i+1]; f=(L*fr-acc)/d if d else 0
            p=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
            # bearing in screen space over a wider window
            a2=best[max(0,i-3)]; b2=best[min(len(best)-1,i+4)]
            dx=(b2[1]-a2[1])*math.cos(math.radians(42.4)); dy=-(b2[0]-a2[0])
            ang=math.degrees(math.atan2(dy,dx))
            if ang>90: ang-=180
            if ang<-90: ang+=180
            labels.append(dict(n=nm,p=[round(p[0],6),round(p[1],6)],a=round(ang,1),k=r['k']))
            break
        acc+=d
waters=[dict(n=t['tags']['name']) for t in R if t['tags'].get('natural')=='water']
out=dict(
  bounds=[[S,W],[N,E]], farm=list(FARM),
  trails=[dict(k=t['k'],n=t['name'],hw=t['hw'],s=t['surf'],l=round(t['len']),land=t['land'],g=r6(t['g'])) for t in trails],
  bct=[r6(g) for g in bct],
  lands=[dict(id=L['id'],n=L['name'],o=L['owner'],a=L['access'],m=round(L['m']),mm=round(L['mm']),d=round(L['d']),bb=r6(L["bb"]),names=sorted(L['n']),
       outer=[r6(r) for r in L['outer']]) for L in lands],
  labels=labels)
js="window.FARMDATA="+json.dumps(out,separators=(',',':'))+";\n"
open(OUT,'w').write(js)
print('trails',len(trails),{k:sum(1 for t in trails if t['k']==k) for k in('trail','member','track','closed')})
print('bct segs',len(bct),'labels',[ (l['n'],l['a']) for l in labels])
for L in lands: print(f"{L['name']:45s} {L['m']:7.0f} m trail  {L['d']:6.0f} m away  {L['owner']}  {sorted(L['n'])}")
print('bytes',len(js))
