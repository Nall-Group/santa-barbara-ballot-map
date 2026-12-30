import csv,sys,re,json,numpy as np,pandas as pd
D="/mnt/user-data/uploads/cvr/data/"
F={2024:D+"CastVoteRecord_Export_20250214081759.csv",2026:D+"CVR_Export_20261202150612.csv"}
y=int(sys.argv[1])
with open(F[y],encoding='utf-8-sig',newline='') as h:
    r=csv.reader(h); next(r); c=next(r); s=next(r); p=next(r)
cols=[f"c{i}" for i in range(len(s))]
df=pd.read_csv(F[y],skiprows=4,header=None,names=cols,dtype=str,encoding='utf-8-sig',index_col=False)
meta=df[cols[:8]].copy(); meta.columns=p[:8]
for k in ['CvrNumber','TabulatorNum','BatchId','RecordId']: meta[k]=meta[k].str.extract(r'(\d+)')[0].astype(int)
meta['prec']=meta.PrecinctPortion.str.split(' ').str[0]
meta['CountingGroup']=meta.CountingGroup.astype(str)
V=np.full((len(df),len(cols)-8),-1,np.int8)
bad=set()
for j,k in enumerate(cols[8:]):
    x=df[k].fillna('').str.replace(r'[="]','',regex=True); bad|=set(x.unique())
    V[:,j]=x.map({'':-1,'0':0,'1':1}).fillna(-9).astype(np.int8)
print(y,V.shape,"cell values",bad,"dup CvrNumber",meta.CvrNumber.duplicated().sum(),"precincts",meta.prec.nunique(),"portions",meta.PrecinctPortion.nunique())
con={}
for j,(a,b,q) in enumerate(zip(c[8:],s[8:],p[8:])): con.setdefault(a,[]).append((j,b,q))
over=[]
for a,l in con.items():
    m=int(re.search(r'Vote For=(\d+)',a)[1]); t=(V[:,[x[0] for x in l]]==1).sum(1)
    if (t>m).any(): over.append((a[:50],int((t>m).sum())))
print("overvoted rows",over)
meta.drop(columns=['ImprintedId']).to_pickle(f"meta{y}.pkl"); np.save(f"V{y}.npy",V); json.dump(con,open(f"con{y}.json",'w'))
n=meta.groupby('prec').size().sort_values(); print(n.describe()); print(sorted(meta.prec.unique())[:40])
