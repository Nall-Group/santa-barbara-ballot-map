import numpy as np,pandas as pd,json
m=pd.read_pickle('meta2026.pkl');V=np.load('V2026.npy');con=json.load(open('con2026.json'))
m['card']=np.where(V[:,0]!=-1,1,2)
s=m.sort_values(['TabulatorNum','BatchId','RecordId']); 
new=(s.TabulatorNum.diff()!=0)|(s.BatchId.diff()!=0)|(s.RecordId.diff()!=1)|(s.PrecinctPortion!=s.PrecinctPortion.shift())
s['run']=new.cumsum()
g=s.groupby('run').card.agg(['size','sum']); two=g[g['size']==2]
print("runs of two: {1,1}",(two['sum']==2).sum(),"{1,2}",(two['sum']==3).sum(),"{2,2}",(two['sum']==4).sum(),"singles",(g['size']==1).sum())
ok=two.index[two['sum']==3]; p=s[s.run.isin(ok)]
A=p[p.card==1];B=p[p.card==2]; a=A.set_index('run').index; B=B.set_index('run').loc[a]
i=A.index.values; j=p[p.card==2].reset_index().set_index('run')['index'].loc[a].values
np.save('pairs.npy',np.c_[i,j]); print("pairs",len(i))
m['paired']=False; m.loc[np.r_[i,j],'paired']=True
print(m.groupby(['CountingGroup','card']).paired.mean())
q=m[m.card==1].groupby('prec').paired.agg(['mean','size']); print("pair rate by precinct size",q.groupby(pd.qcut(q['size'],5))['mean'].mean().round(2).to_dict(),"zero",(q['mean']==0).sum())
def share(c,k,idx):
    l=[t for n,t in con.items() if n.startswith(c)][0]; x=V[idx][:,[t[0] for t in l]]; return round((x[:,k]==1).sum()/(x==1).sum(),4)
al1=np.where(m.card==1)[0];al2=np.where(m.card==2)[0]
for c,k in (("Governor",1),("City of Santa Barbara Mayor",1)): print(c,"all",share(c,k,al1),"paired",share(c,k,i))
for c in ["Proposition %d "%n for n in (1,3,39,40,43,45)]: print(c,"all",share(c,0,al2),"paired",share(c,0,j))
def col(c,k,idx):
    l=[t for n,t in con.items() if n.startswith(c)][0]; x=V[idx][:,[t[0] for t in l]]; return np.where((x==1).any(1),(x[:,k]==1)*1.,np.nan)
def cor(x,y):
    o=~np.isnan(x+y); return round(np.corrcoef(x[o],y[o])[0,1],3)
gov=col("Governor",1,i); first=(m.RecordId.values[i]<m.RecordId.values[j]); rng=np.random.default_rng(0)
pr=m.prec.values[i]; ordr=np.argsort(pr,kind='stable'); sh=np.arange(len(i)); 
for _,ix in pd.Series(range(len(i))).groupby(pr): sh[ix.values]=rng.permutation(ix.values)
for n in (1,39,40,45):
    y=col("Proposition %d "%n,0,j); print("Gov x Prop",n,"card1 first",cor(gov[first],y[first]),"card2 first",cor(gov[~first],y[~first]),"shuffled in precinct",cor(gov,y[sh]))
