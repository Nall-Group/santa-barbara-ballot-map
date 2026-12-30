import geopandas as gpd,pandas as pd,numpy as np,json,shapely
from regs import R
def rd(f): 
    g=gpd.read_file(f); k=[c for c in g.columns if c in('srprec','PRECINCT','mprec')][0]; g=g.rename(columns={k:'prec'})[['prec','geometry']].dropna().to_crs(3310); g['geometry']=g.geometry.make_valid(); return g.dissolve('prec').reset_index()
F={'g24':'gis24/srprec_083_g24_v01/srprec_083_g24_v01.geojson','p26':'gis26/srprec_083_p26_v01/srprec_083_p26_v01.geojson','s25':'gis25/srprec/srprec_083_s25_v01.geojson','p26m':'gis26/mprec_083_p26_v01/mprec_083_p26_v01.geojson'}
S={k:rd(v) for k,v in F.items()}
m4=pd.read_pickle('meta2024.pkl').prec.value_counts(); a=pd.DataFrame({'b':m4}).join(R['g24']); a['p']=a.index.str[:2]; e=a.groupby('p')[['b','tot']].sum(); exp=(e.b/e.tot)*(.643/.767); print(exp.round(2).to_dict())
o=pd.read_pickle('match26.pkl'); rows=[]
for _,x in o.iterrows():
    ex=exp.get(x.prec[:2],.6)
    if not .3<ex<.8: ex=.6
    best=next((s for s in ('p26','s25','g24','p26m') if s in x.cands and .8<=x.ballots/R[s].tot[x.prec]/ex<=1.25),None)
    if best: rows.append((x.prec,x.ballots,best,S[best].set_index('prec').geometry.get(x.prec)))
g=gpd.GeoDataFrame(rows,columns=['prec','ballots','src','geometry'],crs=3310)
pr={'p26':0,'s25':1,'g24':2,'p26m':3}; g['k']=g.src.map(pr); g=g.sort_values(['k','ballots'],ascending=[True,False]).reset_index(drop=True); keep=[]; drop=[]
for i,r in g.iterrows():
    A=r.geometry; ov=sum(A.intersection(g.geometry[j]).area for j in keep)/A.area
    (drop.append((r.prec,r.src,round(ov,2),r.ballots)) if ov>.1 else keep.append(i))
g=g.loc[keep]; print("dropped overlap",drop); print("2026 mapped",len(g),"of",len(o),"ballot share",g.ballots.sum()/o.ballots.sum(),g.groupby('src').ballots.agg(['size','sum']).to_dict())
a24=S['g24'][S['g24'].prec.isin(m4.index)]; print("2024 mapped",len(a24),m4[a24.prec].sum()/m4.sum())
ar=S['p26m'].assign(prec=lambda d:d.prec.str[:2]).dissolve('prec').reset_index(); ar=ar[ar.prec.str.match(r'\d\d')]; print(sorted(ar.prec))
def out(d,tol):
    d=d.copy(); d['geometry']=shapely.coverage_simplify(d.geometry.values,tol) if shapely.coverage_is_valid(d.geometry.values) else d.geometry.simplify(tol)
    r={}
    for _,x in d.iterrows():
        P=[p for p in getattr(x.geometry,'geoms',[x.geometry]) if p.geom_type=='Polygon' and p.area>2000]
        r[x.prec]=[[[int(round(v)) for c in ring.coords for v in c] for ring in [p.exterior,*p.interiors]] for p in P]
    return r
J={'p2024':out(a24,18),'p2026':out(g,18),'areas':out(ar,30),'src26':dict(zip(g.prec,g.src))}
print(ar.set_index('prec').geometry.bounds.round()); s=json.dumps(J,separators=(',',':')); open('geo.json','w').write(s); print(len(s))
import os; os.makedirs('gisout',exist_ok=True); L={'p26':'June 2026 primary consolidated','s25':'2025 special consolidated','g24':'November 2024 consolidated','p26m':'June 2026 single map precinct'}
g.assign(shape_source=g.src.map(L))[['prec','ballots','shape_source','geometry']].to_crs(4326).to_file('gisout/precincts_2026_provisional.geojson'); a24.assign(ballots=m4[a24.prec].values).to_crs(4326).to_file('gisout/precincts_2024.geojson')
