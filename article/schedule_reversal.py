from itertools import combinations
from schedule_stability import HERE,cases,sha256,np,folds,F

PLAN='3cd496eb6326cdcd183187116806bfdc6451c195fa6a51ba62995cb8332e1be3'

def check(x,unit,seeds,keep):
    cost=x[keep]
    ids=np.flatnonzero(keep)
    n=len(ids)
    def fmt(z,scale=1):
        return f'{float(F(z,n*unit*scale)):.12e}'
    def test(name,bits,flip):
        direct=cost[np.arange(n),bits]
        total=direct.sum(axis=0)
        if flip:
            trial=total+(cost[np.arange(n),1-bits]-direct)
        else:
            trial=total[None,:]
        ok=np.flatnonzero(trial.max(axis=1)*10**9 < -n*unit)
        if len(ok):
            i=ok[0]
            final=bits.copy()
            if flip:
                final[i]^=1
            return ['win',name,ids[i] if flip else '-',','.join(map(str,ids[final==1])) or '-',
                    *map(fmt,trial[i])]
    for flip in [False,True]:
        for name,seed in seeds:
            result=test(name,seed[keep],flip)
            if result:
                return result
    for k in range(1,7):
        for group in combinations(range(6),k):
            name='c'+''.join(map(str,group))
            score=cost[:,:,list(group)].sum(axis=2)
            minimum=score.min(axis=1).sum()
            if minimum*10**9>=-n*unit*k:
                return ['excluded',name,'-','-',fmt(minimum,k)]
            bits=(score[:,1]<score[:,0]).astype(int)
            for flip in [False,True]:
                result=test(name,bits,flip)
                if result:
                    return result
    return ['open']

def main():
    assert __debug__ and sha256((HERE/'ScheduleReversalPlan.md').read_bytes()).hexdigest()==PLAN
    rows=list(cases())[1:4]
    unit=max(r[-1] for r in rows)
    x=np.concatenate([v[:,:,2:]*(unit//s) for name,_,_,v,s in rows],axis=2)
    seeds=[]
    for row in (HERE/'schedule-cross-witness.txt').read_text().splitlines()[1:]:
        g,_,_,late,*_=row.split()
        if 'endpoint' not in g:
            seeds.append((g,np.isin(np.arange(164),list(map(int,late.split(',')))).astype(int)))
    seeds.append(('normal',x[:,:,1::2].sum(axis=2).argmin(axis=1)))
    print('remove status source switch late gaps_or_bound')
    for label,groups in [('pair',np.arange(164)),('fold',folds())]:
        counts={'win':0,'excluded':0,'open':0}
        for i in range(int(max(groups))+1):
            keep=groups!=i
            minimum=x[keep,:,1::2].sum(axis=2).min(axis=1).sum()
            if minimum*10**9>=-3*unit*int(keep.sum()):
                counts['excluded']+=1
                continue
            result=check(x,unit,seeds,keep)
            counts[result[0]]+=1
            print(label+str(i),*result)
        print(label,*counts.values())

if __name__=='__main__':
    main()
