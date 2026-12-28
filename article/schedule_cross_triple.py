from itertools import combinations
from schedule_alias import HERE,cases,np,sha256

PLAN='0a28ead6b6b0405608021c4a11521a2f8af29064c9a0aefa7e5662704e68cffa'

def search(cost,unit,seeds):
    n=len(cost)
    threshold=-n*unit
    def total(bits):
        return cost[np.arange(n),bits].sum(axis=0)
    def win(row):
        return max(row)*10**9<threshold
    print('passing',sum(win(total(bits)) for _,bits in seeds))
    def test(name,bits,k):
        initial=total(bits)
        delta=cost[np.arange(n),1-bits]-cost[np.arange(n),bits]
        for subset in combinations(range(n),k):
            value=initial
            for i in subset:
                value=value+delta[i]
            if win(value):
                final=bits.copy()
                for i in subset:
                    final[i]^=1
                assert np.array_equal(total(final),value)
                print('witness',name,','.join(map(str,subset)) or '-',
                      ','.join(map(str,np.flatnonzero(final))) or '-',
                      *(f'{v/(n*unit):.14e}' for v in value))
                return True
        return False
    for k in range(3):
        for name,bits in seeds:
            if test(name,bits,k):
                return
    for size in range(1,7):
        for subset in combinations(range(6),size):
            label='channels'+''.join(map(str,subset))
            v=cost[:,:,list(subset)].sum(axis=2)
            bits=(v[:,1]<v[:,0]).astype(int)
            if v.min(axis=1).sum()*10**9>=size*threshold:
                print('excluded',label)
                return
            if test(label,bits,0) or test(label,bits,1):
                return
    print('open')

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleCrossTriplePlan.md').read_bytes()).hexdigest()==PLAN
    rows=list(cases())[1:4]
    unit=max(r[-1] for r in rows)
    costs=np.concatenate([v[:,:,2:]*(unit//s) for name,_,_,v,s in rows],axis=2)
    seeds=[]
    for row in (HERE/'schedule-cross-witness.txt').read_text().splitlines()[1:]:
        group,_,_,late,*rest=row.split()
        if 'endpoint' not in group:
            bits=np.zeros(164,dtype=int)
            bits[list(map(int,late.split(',')))]=1
            seeds.append((group,bits))
    search(costs,unit,seeds)
