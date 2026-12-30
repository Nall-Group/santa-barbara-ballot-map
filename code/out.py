import pandas as pd,numpy as np,pickle,os
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.formatting.rule import ColorScaleRule
O='/mnt/project-files/correlations/'; os.makedirs(O,exist_ok=True)
T=pd.concat([pd.read_pickle(f'T{y}.pkl') for y in (2024,2026)])
tot=[]
for y in (2024,2026):
    it,geo,po=pickle.load(open(f'P{y}.pkl','rb')); L=[]
    for g,(r,n) in po.items():
        t,nm=g.split('|'); i,j=np.where(~np.isnan(np.triu(r,1))&(np.triu(np.ones_like(r),1)>0))
        k=[a!=b and it[a]['contest']!=it[b]['contest'] for a,b in zip(i,j)]; i,j=i[k],j[k]
        L.append(pd.DataFrame(dict(geography_type=t,geography=nm,item_a=i,item_b=j,r=r[i,j].round(3),n=n[i,j])))
    P=pd.concat(L); P=P[P.geography_type!='Area']; la=np.array([a['label'] for a in it]); P['item_a']=la[P.item_a]; P['item_b']=la[P.item_b]
    P.to_csv(O+f'all_pairs_{y}.csv.gz',index=False); tot.append((y,len(P),P.geography.nunique()))
print(tot)
N={'share':'Share for item','r_party':'r with Democratic vote','n_party':'Ballots (Democratic r)','r_ideology':'r with ideology score','n_ideology':'Ballots (ideology r)','share_among_dem_voters':'Share among Democratic voters','share_among_rep_voters':'Share among Republican voters','votes':'Votes in contest','geography':'Geography','item':'Ballot item','item_type':'Type','year':'Year'}
notes=["How to read this workbook",
"Each row is one ballot item in one place. A positive r means supporters of that item also tended to vote Democratic, or to score as more liberal.",
"Democratic vote: Harris vs. Trump in 2024, Becerra vs. Hilton in 2026. Other candidates and blanks are left out.",
"Ideology score: first principal component of the state propositions that year, higher = closer to Democratic voters. A proposition is left out of the score it is compared with.",
"Items: yes vs. no on measures; one candidate vs. everyone else who voted in the contest for races. Two-candidate races have one row. Candidates under 5% are omitted, as are uncontested races.",
"Blank r means under 50 usable ballots, or fewer than 5 on one side. Shares are blank under 50 votes.",
"2026 candidate races and measures are on separate ballot cards. Comparisons across the two use only clean pairs: 93,935 of about 160,600 ballots (58%). Mail ballots pair at 62% and poll ballots at 30%, so those rows lean toward mail voters.",
"Correlations between yes/no votes are limited when a precinct is lopsided, so a small r can reflect near-agreement as well as a weak link. Check the shares beside it.",
"Ballot jurisdictions are the areas that voted on a district contest that year, so districts with nothing on the ballot do not appear.",
"The county blanked 68 ballots (136 cards) in very small precinct groups in the 2026 file. They are excluded."]
with pd.ExcelWriter(O+'party_ideology_correlations.xlsx',engine='openpyxl') as w:
    pd.DataFrame(notes).to_excel(w,sheet_name='Read me',index=False,header=False)
    for t,s in (('County','County'),('Municipality','Municipalities'),('Supervisor district','Supervisor districts'),('Ballot jurisdiction','Ballot jurisdictions'),('Precinct','Precincts')):
        d=T[T.geography_type==t].copy(); d=d[~d.item.str.startswith('President')&~d.item.str.startswith('Democratic vote')]
        d=d[['year','geography','item','item_type','votes','share','r_party','n_party','r_ideology','n_ideology','share_among_dem_voters','share_among_rep_voters']].rename(columns=N); d.to_excel(w,sheet_name=s,index=False)
        x=w.sheets[s]; x.freeze_panes='D2'; x.auto_filter.ref=x.dimensions
        for c,wd in zip('ABCDEFGHIJKL',(7,34,70,24,12,11,14,14,14,14,15,15)): x.column_dimensions[c].width=wd
        for c in x[1]: c.font=Font(bold=True); c.alignment=Alignment(wrap_text=True,vertical='top'); c.fill=PatternFill('solid',fgColor='E8ECEF')
        for c in 'FKL':
            for q in x[c][1:]: q.number_format='0%'
        for c in 'GI':
            for q in x[c][1:]: q.number_format='0.00'
            x.conditional_formatting.add(f'{c}2:{c}{x.max_row}',ColorScaleRule(start_type='num',start_value=-1,start_color='E08A5B',mid_type='num',mid_value=0,mid_color='FFFFFF',end_type='num',end_value=1,end_color='5B8FD0'))
    r=w.sheets['Read me']; r.column_dimensions['A'].width=120; r['A1'].font=Font(bold=True,size=14)
    for c in r['A']: c.alignment=Alignment(wrap_text=True)
T.to_csv(O+'party_ideology_correlations.csv',index=False)
m=T[(T.geography_type=='Municipality')&(T.item_type=='Local measure')][['year','geography','item','votes','share','r_party','r_ideology','n_party']]; print(m[m.votes>300].round(2).to_string())
