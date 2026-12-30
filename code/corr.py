import numpy as np,pandas as pd,json,re,sys,pickle
y=int(sys.argv[1]); m=pd.read_pickle(f'meta{y}.pkl');V=np.load(f'V{y}.npy');con=json.load(open(f'con{y}.json'))
CITY={'12':'Santa Barbara','22':'Santa Barbara','32':'Santa Barbara','11':'Carpinteria','23':'Goleta','33':'Goleta','34':'Solvang','35':'Buellton','36':'Lompoc','47':'Santa Maria','57':'Santa Maria','58':'Guadalupe'}
if y==2026:
    P=np.load('pairs.npy'); keep=np.ones(len(m),bool); keep[P[:,1]]=False
    c2=[j for l in con.values() for j,_,_ in l if (V[P[:,1],j]!=-1).any()]
    c2=np.array(c2); assert (V[P[:,0]][:,c2]==-1).all()
    V[np.ix_(P[:,0],c2)]=V[np.ix_(P[:,1],c2)]
    V=V[keep]; m=m[keep].reset_index(drop=True)
def nice(s): return ' '.join(w if w.isupper() and len(w)<3 else w.capitalize() for w in re.sub(r'\s+',' ',s).split(' '))
items=[];cols=[]
for k,l in con.items():
    base=re.sub(r'\s+',' ',re.sub(r'\s*\(Vote For=.*','',k)).strip(); vf=int(re.search(r'Vote For=(\d+)',k)[1])
    J=[t[0] for t in l]; x=V[:,J]; voted=(x==1).any(1); nm=[t[1] for t in l]; pt=[t[2] for t in l]
    real=[i for i,a in enumerate(nm) if 'rite-in' not in a.lower()]
    yn=[a.replace(' ','') for a in nm]; ism=yn[0] in('YES','BONDS-YES')
    typ=('State proposition' if base.startswith('Prop') else 'Local measure' if base.startswith('Measure') else 'Judge retention' if ism else 'Partisan race' if any(p for p in pt) and not base.startswith('State Sup') else 'Local or nonpartisan race')
    if ism: use=[0]
    elif len(real)<2: continue
    else:
        t=(x==1).sum(0); use=sorted(real,key=lambda i:-t[i])
        if vf==1 and len(real)==2: use=[next((i for i in real if pt[i]=='DEM'),use[0])] if len({pt[i] for i in real})>1 else use[:1]
        else: use=[i for i in use if t[i]/voted.sum()>=.05]
    for i in use:
        c=np.where(voted,(x[:,i]==1)*1.,np.nan).astype(np.float32)
        lab=base if ism else f"{base}: {nice(nm[i])}"
        items.append(dict(id=len(items),label=lab+(' (yes)' if ism else ''),contest=base,type=typ,party=pt[i],multi=vf>1)); cols.append(c)
X=np.column_stack(cols); lab=[i['label'] for i in items]
top=next(i for i,a in enumerate(items) if a['contest'].startswith('President' if y==2024 else 'Governor') and a['party']=='DEM')
if y==2024: # two-party version of the anchor
    jr=[t[0] for t in con[next(k for k in con if k.startswith('President'))] if t[2]=='REP'][0]
    a=X[:,top].copy(); a[(a==0)&(V[:,jr]!=1)]=np.nan
else: a=X[:,top].copy()
X[:,top]=a; items[top]['label']='Democratic vote ('+('Harris vs. Trump' if y==2024 else 'Becerra vs. Hilton')+')'; lab[top]=items[top]['label']
sp=[i for i,t in enumerate(items) if t['type']=='State proposition']
Z=X[:,sp]; ok=(~np.isnan(Z)).mean(1)>=.5; C=pd.DataFrame(Z).corr().values; w,vec=np.linalg.eigh(C); v=vec[:,-1]; sd=np.nanstd(Z,0); mu=np.nanmean(Z,0)
S=np.nan_to_num((Z-mu)/sd)*v; W=(~np.isnan(Z))*np.abs(v)
def score(ex=None):
    q=np.ones(len(sp),bool); 
    if ex is not None:q[ex]=False
    s=S[:,q].sum(1)/np.maximum(W[:,q].sum(1),1e-9); s[~ok]=np.nan; return s
ide=score(); o=~np.isnan(ide+a); sg=np.sign(np.corrcoef(ide[o],a[o])[0,1])
print(y,"rows",len(X),"items",len(items),"PC1 share",round(w[-1]/w.sum(),2),"2nd",round(w[-2]/w.sum(),2),"r(ideology,top)",round(abs(np.corrcoef(ide[o],a[o])[0,1]),3)); print({lab[sp[i]][:40]:round(float(sg*v[i]),2) for i in range(len(sp))})
IDE=np.column_stack([sg*(score(sp.index(i)) if i in sp else ide) for i in range(len(items))])
geo={}
pr=m.prec.values; ps=sorted(set(pr)); idx={p:np.where(pr==p)[0] for p in ps}
geo['County|Santa Barbara County']=ps
for c in sorted(set(CITY.values())): geo['Municipality|'+c]=[p for p in ps if CITY.get(p[:2])==c]
geo['Municipality|Unincorporated area']=[p for p in ps if p[:2] not in CITY]
for d in '12345': geo['Supervisor district|District '+d]=[p for p in ps if p[0]==d]
for k,l in con.items():
    if k.startswith(('Prop','Presid','Gover')) : continue
    e=set(pr[(V[:,l[0][0]]!=-1)]); 
    if len(e)>.98*len(ps): continue
    b=re.sub(r'\s*\(Vote For=.*','',k); b=re.sub(r'^Measure \w+ ','',b) if b.startswith('Measure') else re.sub(r' (Gov Bd Mbr|Member City Council|Director|Mayor|City Clerk|Treasurer)\b','',b)
    b=re.sub(r'\s*- *Short Term|\s+-\s+.*$','',b).strip(); b=re.sub(r'\s+',' ',b); es=sorted(e)
    if any(set(v)==e for v in geo.values()): continue
    geo['Ballot jurisdiction|'+b]=es
for a2 in sorted({p[:2] for p in ps}): geo['Area|'+a2]=[p for p in ps if p[:2]==a2]
for p in ps: geo['Precinct|'+p]=[p]
MIN=50
def cc(x,z):
    q=~np.isnan(x+z); n=q.sum()
    if n<MIN: return n,np.nan
    x,z=x[q],z[q]
    if min(x.sum(),n-x.sum())<5 or z.std()==0 or (set(np.unique(z))<={0,1} and min(z.sum(),n-z.sum())<5): return n,np.nan
    return n,np.corrcoef(x,z)[0,1]
rows=[]; pairsout={}
M=(~np.isnan(X)).astype(np.float32); X0=np.nan_to_num(X)
for g,pl in geo.items():
    ii=np.concatenate([idx[p] for p in pl]); t,name=g.split('|')
    Mi,Xi=M[ii],X0[ii]; n=Mi.T@Mi; sx=Xi.T@Mi; sxy=Xi.T@Xi; sx=sx.astype(float);n=n.astype(float); sy=sx.T
    with np.errstate(all='ignore'):
        r=(n*sxy-sx*sy)/np.sqrt(sx*(n-sx)*sy*(n-sy))
    bad=(n<MIN)|(np.minimum(sx,n-sx)<5)|(np.minimum(sy,n-sy)<5); r[bad]=np.nan
    pairsout[g]=(r.astype(np.float32),n.astype(np.int32))
    for i,it in enumerate(items):
        if n[i,i]==0: continue
        x=X[ii,i]; n1,r1=cc(x,a[ii]) if i!=top else (int(n[i,i]),np.nan); n2,r2=cc(x,IDE[ii,i])
        A=a[ii]; big=n[i,i]>=MIN
        dem=np.nanmean(x[A==1]) if ((A==1)&~np.isnan(x)).sum()>=25 else np.nan; rep=np.nanmean(x[A==0]) if ((A==0)&~np.isnan(x)).sum()>=25 else np.nan
        rows.append(dict(year=y,geography_type=t,geography=name,item=it['label'],item_type=it['type'],votes=int(n[i,i]),share=np.nanmean(x) if big else np.nan,r_party=r1,n_party=n1,r_ideology=r2,n_ideology=n2,share_among_dem_voters=dem if big else np.nan,share_among_rep_voters=rep if big else np.nan))
T=pd.DataFrame(rows); T.to_pickle(f'T{y}.pkl'); pickle.dump((items,geo,pairsout),open(f'P{y}.pkl','wb'))
c=T[T.geography_type=='County']; pd.set_option('display.width',200,'display.max_colwidth',75,'display.max_rows',200)
print(c[['item','votes','share','r_party','n_party','r_ideology']].round(3).to_string(index=False)); print(T.groupby('geography_type').agg(g=('geography','nunique'),rows=('item','size'),ok=('r_party','count')))
print([g for g in geo if g.startswith('Ballot')])
