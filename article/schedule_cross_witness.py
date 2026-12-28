from itertools import combinations
from schedule_alias import HERE,F,cases,np,sha256

PLAN='200cc5e4e17086156f15cbe9df726409992d8f15afc6336c91be6dec5faec046'

def find(gaps,a,b,t):
    names=list(gaps)
    sources=[('bound',t.numerator*gaps[a]+(t.denominator-t.numerator)*gaps[b])]
    for k in range(1,5):
        for sub in combinations(names,k):
            sources.append(('+'.join(sub),sum(gaps[c] for c in sub)))
    costs=np.stack(list(gaps.values()),axis=-1)
    for name,x in sources:
        bits=(x[:,1]<x[:,0]).astype(int)
        direct=costs[np.arange(164),bits]
        total=direct.sum(axis=0)
        delta=costs[np.arange(164),1-bits]-direct
        for i in range(-1,164):
            result=total if i<0 else total+delta[i]
            if max(result)*10**9 < -164*unit:
                if i>=0:
                    bits[i]^=1
                return [name,i,','.join(map(str,np.flatnonzero(bits))),*(f'{v/(164*unit):.14e}' for v in result)]
    return ['open']

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleCrossWitnessPlan.md').read_bytes()).hexdigest()==PLAN
    rows=list(cases())[:4]
    unit=max(r[-1] for r in rows)
    print('fits source switch late rough1 normal1 rough2 normal2')
    for row in (HERE/'schedule-cross.txt').read_text().splitlines()[1:]:
        group,a,b,t,_,status,_=row.split()
        if status=='open':
            gaps={name+'_'+label:v[:,:,j]*(unit//s) for name,_,_,v,s in rows
                  if name in group.split(',') for j,label in enumerate(['r','n'],2)}
            print(group,*find(gaps,a,b,F(t)))
