import pandas as pd,numpy as np,json
def reg(f):
    d=pd.read_csv(f,dtype=str); d.columns=[c.lower() for c in d.columns]; k=[c for c in d.columns if c in('srprec','rgprec')][0]
    d=d[d[k].str.contains('-',na=False)]; return d.assign(tot=d.totreg_r.astype(float),dem=d.dem.astype(float)).groupby(k)[['tot','dem']].sum()
def feats(f): return {x['properties'].get('srprec') or x['properties'].get('PRECINCT') or x['properties'].get('mprec') for x in json.load(open(f))['features']}
R={'p26':reg('reg/p26_srprec.csv'),'s25':reg('reg/s25_srprec.csv'),'g24':reg('reg/g24_srprec.csv'),'p26m':reg('reg/p26_rgprec.csv')}
G={'p26':feats('gis26/srprec_083_p26_v01/srprec_083_p26_v01.geojson'),'s25':feats('gis25/srprec/srprec_083_s25_v01.geojson'),'g24':feats('gis24/srprec_083_g24_v01/srprec_083_g24_v01.geojson'),'p26m':feats('gis26/mprec_083_p26_v01/mprec_083_p26_v01.geojson')}
