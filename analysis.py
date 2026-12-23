"""Run python analysis.py path/to/olist.zip. Only aggregates leave memory."""
import sys, zipfile, json, hashlib
from pathlib import Path
import pandas as pd, numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
out=Path(__file__).resolve().parent
path=Path(sys.argv[1])
z=zipfile.ZipFile(path)
def read(name):
    return pd.read_csv(z.open('olist_'+name+'_dataset.csv'))
o=read('orders')
c=read('customers')
s=read('sellers')
i=read('order_items')
assert o.order_id.is_unique and not i.duplicated(['order_id','order_item_id']).any()
assert i.order_id.isin(o.order_id).all() and i.seller_id.isin(s.seller_id).all()
assert o.customer_id.isin(c.customer_id).all()
o=o.merge(c[['customer_id','customer_state']],validate='1:1').set_index('order_id')
i=i.merge(s[['seller_id','seller_state']],validate='m:1')
i['cross']=i.seller_state.ne(i.order_id.map(o.customer_state))
a=i.groupby('order_id').agg(items=('price','size'),value=('price','sum'),freight=('freight_value','sum'),cross=('cross','max'),sellers=('seller_id','nunique'))
o=o.join(a,validate='1:1')
o['date']=pd.to_datetime(o.order_purchase_timestamp)
o['due']=pd.to_datetime(o.order_estimated_delivery_date).dt.normalize()
o['end']=pd.to_datetime(o.order_delivered_customer_date)
o['promise']=(o.due-o.date.dt.normalize()).dt.days
d=o[o.order_status.eq('delivered')].copy()
q=dict(raw=len(o),items=len(i),delivered=len(d),missing_end=int(d.end.isna().sum()),missing_items=int(d['items'].isna().sum()),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
d=d[(d.end>=d.date)&(d.promise>0)&d['items'].notna()].copy()
d['late']=(d.end.dt.normalize()>d.due).astype(int)
d['days']=(d.end-d.date).dt.total_seconds()/86400
d['month']=d.date.dt.strftime('%Y-%m')
d['weekday']=d.date.dt.dayofweek
d['state']=d.customer_state
d['lane']=np.where(d.cross,'Interstate','Within state')
d['window']=pd.cut(d.promise,[0,14,21,10000],labels=['1-14','15-21','22+'])
d['cross']=d.cross.astype(int)
d=d.sort_values('date')
features=['promise','cross','items','sellers','freight','value']
X=pd.concat([d[features],pd.get_dummies(d[['state','weekday']].astype(str),dtype=int)],axis=1)
assert X.notna().all().all()
cut='2018-06-01'
tr=(d.date<'2018-05-01')&(d.end<cut)
te=(d.date>=cut)&(d.date<'2018-09-01')
t=d[te].copy()
y=t.late.to_numpy()
q.update(valid=len(d),train=int(tr.sum()),train_late=int(d[tr].late.sum()),test=len(t),late=int(y.sum()),test_raw=int(((o.date>=cut)&(o.date<'2018-09-01')).sum()))
scores={}
metrics=[]
for name,m in [('Constant',None),('Logistic',make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))),('Forest',RandomForestClassifier(n_estimators=120,min_samples_leaf=40,random_state=42,n_jobs=3))]:
    p=np.full(len(t),d[tr].late.mean()) if m is None else m.fit(X.loc[tr],d.late[tr]).predict_proba(X.loc[te])[:,1]
    scores[name]=p
    metrics.append(dict(model=name,auc=roc_auc_score(y,p),ap=average_precision_score(y,p),brier=brier_score_loss(y,p)))
# Daily capacity, ties broken by purchase time. Monte Carlo null uses sampling without replacement.
rng=np.random.default_rng(42)
scores['Shortest']=-t.promise.to_numpy()
rows=[]
for cap in [5,10,20,30]:
    sim=np.zeros(2000,dtype=int)
    flagged={name:np.zeros(len(t),bool) for name in ['Logistic','Forest','Shortest']}
    for ix in t.groupby(t.date.dt.date).indices.values():
        n=round(len(ix)*cap/100)
        if n==0: continue
        l=y[ix].sum()
        sim+=rng.hypergeometric(l,len(ix)-l,n,size=len(sim))
        for name,f in flagged.items():
            f[ix[np.argsort(-scores[name][ix],kind='stable')[:n]]]=True
    for name,f in flagged.items():
        rows.append(dict(model=name,cap=cap,review=int(f.sum()),hits=int(y[f].sum()),random=sim.mean(),low=int(np.percentile(sim,2.5)),high=int(np.percentile(sim,97.5))))
        if name=='Logistic': t['hit'+str(cap)]=f*y
g=t.groupby(['month','state','lane','window'],observed=True).agg(n=('late','size'),late=('late','sum'),days=('days','sum'),**{'hit'+str(b):('hit'+str(b),'sum') for b in [5,10,20,30]}).reset_index()
assert g.n.sum()==len(t) and g.late.sum()==y.sum()
for name,frame in [('segments',g),('metrics',pd.DataFrame(metrics)),('capacity',pd.DataFrame(rows))]:
    frame.to_csv(out/(name+'.csv'),index=False)
(out/'audit.json').write_text(json.dumps(q,indent=2))
print(q,metrics,rows[2:4])
print(t.groupby('month').late.agg(['size','sum','mean']))
print(t.groupby('lane').late.agg(['size','mean']))
print(t.groupby('window',observed=True).late.agg(['size','mean']))

