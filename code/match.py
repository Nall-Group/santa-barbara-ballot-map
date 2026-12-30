import pandas as pd,numpy as np,json
def reg(f):
    d=pd.read_csv(f,dtype=str); d.columns=[c.lower() for c in d.columns]; k=[c for c in d.columns if c in('srprec','rgprec')][0]
    d=d[d[k].str.contains('-',na=False)]; return d.assign(tot=d.totreg_r.astype(float),dem=d.dem.astype(float)).groupby(k)[['tot','dem']].sum()
def feats(f): return {x['properties'].get('srprec') or x['properties'].get('PRECINCT') or x['properties'].get('mprec') for x in json.load(open(f))['features']}
R={'p26':reg('reg/p26_srprec.csv'),'s25':reg('reg/s25_srprec.csv'),'g24':reg('reg/g24_srprec.csv'),'p26m':reg('reg/p26_rgprec.csv')}
G={'p26':feats('gis26/srprec_083_p26_v01/srprec_083_p26_v01.geojson'),'s25':feats('gis25/srprec/srprec_083_s25_v01.geojson'),'g24':feats('gis24/srprec_083_g24_v01/srprec_083_g24_v01.geojson'),'p26m':feats('gis26/mprec_083_p26_v01/mprec_083_p26_v01.geojson')}
if __name__!="__main__": raise SystemExit
m4=pd.read_pickle('meta2024.pkl').prec.value_counts(); x=pd.DataFrame({'b':m4}).join(R['g24'],how='left'); x['r']=x.b/x.tot
print("2024 ratio",x.r.describe().round(3).to_dict(),"no geom",[p for p in x.index if p not in G['g24']]); print("2024 outliers",x[(x.r<.6)|(x.r>.92)].round(2).to_string())
m6=pd.read_pickle('meta2026.pkl'); V=np.load('V2026.npy'); b=m6[V[:,0]!=-1].prec.value_counts(); 
o=[]
for p,n in b.items():
    c=[(abs(n/R[s].tot[p]-.643),s,n/R[s].tot[p]) for s in R if p in R[s].index and p in G[s] and R[s].tot[p]>0]
    # prefer the newest consolidated shape when it fits
    ok=[t for t in c if .5<=t[2]<=.8]; best=next((t for s in ('p26','s25','g24','p26m') for t in ok if t[1]==s),None)
    o.append(dict(prec=p,ballots=n,src=best[1] if best else None,ratio=best[2] if best else None,cands={t[1]:round(t[2],2) for t in c}))
o=pd.DataFrame(o); o.to_pickle('match26.pkl'); print(o.src.value_counts(dropna=False)); print(o.groupby(o.src.fillna('none')).ballots.sum()/o.ballots.sum()); print(o[o.src.isna()&(o.cands.str.len()>0)].to_string())
print(o[o.src.notna()].ratio.describe())
