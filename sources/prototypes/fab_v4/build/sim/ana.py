import json,random,sys
from pathlib import Path
from statistics import mean
def load(d): return {r['id']:r for f in sorted(Path(d).glob('o*.jsonl')) for r in map(json.loads,filter(str.strip,f.read_text().splitlines()))}
def one(r):
    p=1
    ks=[k for k in r['leave']]
    for k in ks: p*=1-(r['leave'][k] or 0)
    # 下過注：新版 C3 後、舊版 A2／B2 後
    seq=ks; bet={'C':'C3','A':'A2','B':'B2'}[r['door']]; q=1
    for k in seq:
        q*=1-(r['leave'][k] or 0)
        if k==bet: break
    m=max(q-p,0); o={'reach':p,'go':r['go'] or 0}
    for t in('self','r1','r2'): o[t]=p*(r['stop'][t] or 0)+m*(r['mid'][t] or 0)
    # 混合：設提醒的人走 r1，其他 self
    c=(r['cal'] or 0); o['mix']=p*(c*(r['stop']['r1'] or 0)+(1-c)*(r['stop']['self'] or 0))+m*(r['mid']['self'] or 0)
    o['stop_self'],o['stop_r1'],o['stop_r2']=[(p*(r['stop'][t] or 0)) for t in('self','r1','r2')]
    for k in('cal','d3','d4','proof','warm','care','mine','open','easy','solve1'): o[k]=r.get(k)
    for k,v in r['like'].items(): o['L'+k]=v
    o['slow']=r['pace']=='太慢'; o['long']=r['length']=='太長'; o['fast']=r['pace']=='太快'; o['short']=r['length']=='太短'
    return o
def agg(R,ids,k):
    v=[one(R[i]).get(k) for i in ids]; v=[x for x in v if x is not None]
    if k.startswith('stop_'): return sum(v)/sum(one(R[i])['reach'] for i in ids)
    return mean(v) if v else float('nan')
if __name__=='__main__':
    A={d:load(d) for d in sys.argv[1:]}; com=set.intersection(*[set(x) for x in A.values()]); print({d:len(x) for d,x in A.items()},'共同',len(com))
    ids=sorted(com); K=list(one(next(iter(A['new'].values())) if 'new' in A else next(iter(A[sys.argv[1]].values()))))
    random.seed(1)
    for k in K:
        row=[agg(A[d],sorted(A[d]),k) for d in A]+[agg(A[d],ids,k) for d in A]
        if len(A)>1:
            a,b=list(A)[:2]; bs=[]
            for _ in range(400):
                s=random.choices(ids,k=len(ids)); bs.append(agg(A[a],s,k)-agg(A[b],s,k))
            bs.sort(); row+=[bs[10],bs[389]]
        print(f'{k:10}',' '.join(f'{x:6.2f}' for x in row))
    from collections import Counter
    for d,R in A.items():
        L={}
        for r in R.values():
            for k,v in r['leave'].items():
                if v is not None:L.setdefault(k,[]).append(v)
        E={}
        for r in R.values():
            for k,v in r['eng'].items():
                if v is not None:E.setdefault(k,[]).append(v)
        print(d,'離開',{k:round(mean(v),2) for k,v in sorted(L.items())},'投入',{k:round(mean(v),1) for k,v in sorted(E.items())})
        print(Counter(r['fav'] for r in R.values()).most_common(6))
