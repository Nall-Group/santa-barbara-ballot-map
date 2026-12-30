import pickle,json,numpy as np,pandas as pd,re,base64,os
SH={2024:{2:'school facility bonds',3:'right to marry',4:'climate and natural resource bonds',5:'easier local housing and infrastructure bonds',6:'end forced prison labor',32:'raise minimum wage',33:'allow local rent control',34:'limit drug revenue spending',35:'Medi-Cal funding',36:'tougher drug and theft sentences'},
2026:{1:'housing affordability bonds',2:'larger rainy day fund',3:'extend high-income tax for schools and health',4:'allow public campaign funding',5:'change recall elections',37:'middle-income homebuyer loans',38:'immunology research bonds',39:'voter ID requirement',40:'one-time tax on certain taxpayers',41:'limit taxes outside spending cap',42:'ban new personal property taxes',43:'limit local revenue measures',44:'clinic 90% spending rule',45:'change environmental review'}}
def short(it,y):
    l=it['label']
    if l.startswith('Proposition'):
        n=int(l.split()[1]); return f'Prop {n}: {SH[y][n]}'
    l=l.replace(' (yes)','')
    for a,b in (('Member City Council ','Council '),('Member City Council','Council'),('Gov Bd Mbr ',''),('Gov Bd Mbr',''),('City of ',''),('City Of ',''),(' TA ',' Area '),('Comm College Dist','Community College'),('Unif Sch Dist','Unified'),('Union High Sch Dist','Union High'),('Sch Dist','School Dist'),('Comm Serv Dist','Community Services'),('Jt ','Joint '),(' - Bond Measure',' bonds'),(' Measure G2026',''),(' Measure J2026','')): l=l.replace(a,b)
    l=re.sub(r'^Measure (\w)20\d\d ',r'Measure \1: ',l).replace('County of Santa Barbara - ','') ; return re.sub(r'\s+',' ',l).strip()
AN={'10':'Unincorporated, District 1','11':'Carpinteria','12':'Santa Barbara, District 1 side','20':'Unincorporated, District 2','22':'Santa Barbara, District 2 side','23':'Goleta, District 2 side','30':'Unincorporated, District 3','32':'Santa Barbara, District 3 sliver','33':'Goleta, District 3 side','34':'Solvang','35':'Buellton','36':'Lompoc','40':'Unincorporated, District 4','47':'Santa Maria, District 4 side','50':'Unincorporated, District 5','57':'Santa Maria, District 5 side','58':'Guadalupe'}
b=lambda a:base64.b64encode(a.tobytes()).decode()
OUT='/mnt/project-files/correlations/map/'; os.makedirs(OUT,exist_ok=True)
G=json.load(open('geo.json')); json.dump(G,open(OUT+'geo.json','w'),separators=(',',':'))
for y in (2024,2026):
    items,geo,po=pickle.load(open(f'P{y}.pkl','rb')); T=pd.read_pickle(f'T{y}.pkl')
    use=[i for i,t in enumerate(items) if 'Donald J. Trump' not in t['label']]; K=len(use)
    IT=[dict(l=short(items[i],y),t='Party and ideology' if items[i]['label'].startswith('Democratic vote') else items[i]['type'],c=items[i]['contest']) for i in use]+[dict(l='Ideology score (state propositions)',t='Party and ideology',c='~ideology')]
    lab={items[i]['label']:k for k,i in enumerate(use)}; assert len(lab)==K; ig={g:d for g,d in T.groupby(T.geography_type+'|'+T.geography)}; GS=[]
    for g,(r,n) in po.items():
        if g not in ig: continue
        t,nm=g.split('|'); r=r[np.ix_(use,use)];n=n[np.ix_(use,use)]; R=np.full((K+1,K+1),np.nan);N=np.zeros((K+1,K+1),int);R[:K,:K]=r;N[:K,:K]=n; sh=np.full(K+1,np.nan)
        for q in ig[g].itertuples():
            if q.item in lab: k=lab[q.item]; R[k,K]=R[K,k]=q.r_ideology; N[k,K]=N[K,k]=q.n_ideology; sh[k]=q.share
        act=np.where(np.diag(N)>0)[0].tolist()+[K]
        iu=np.triu_indices(len(act),1); a=np.array(act); rr=R[a[iu[0]],a[iu[1]]]; nn=N[a[iu[0]],a[iu[1]]]
        q=np.where(np.isnan(rr),-128,np.round(np.nan_to_num(rr)*100)).astype(np.int8)
        ok=q!=-128
        if not ok.any() and t!='Precinct': continue
        GS.append(dict(t=t,g=AN.get(nm,nm) if t=='Area' else nm,k=nm,m=int(np.diag(N)[:K].max()) if np.diag(N)[:K].max()>=10 else 0,a=act,r=b(q),n=b(np.where(ok,nn,0).astype('<u4' if nn.max()>65535 else '<u2')),w=int(nn.max()>65535),s=[None if np.isnan(sh[k]) else round(float(sh[k])*100) for k in act]))
    f=OUT+f'data{y}.json'; json.dump(dict(items=IT,geos=GS),open(f,'w'),separators=(',',':')); print(y,len(IT),len(GS),os.path.getsize(f)); print([i['l'] for i in IT][:200:6])
