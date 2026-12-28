"""Lower and upper bounds for one shared, adjacent history permutation."""
from registration_mix import HERE,sha256,mix,c,limited,prepare,EPS
from registration_count import penalize,frontier,np,Fraction
from registration_trace import evaluate

PLAN='0e000cdae0a2fee4af34fba3bc10b7d65948ac63558889e4d8a424ae4e289714'

def count(ids):
    return int(np.count_nonzero(np.arange(221)!=ids))

def one(bins,costs,k):
    terms=list(mix(costs,k))
    def optimize(price):
        val,ids=limited(bins,penalize(terms,price),1)
        n=count(ids)
        return n,221*val+price*n,ids
    base,identity=limited(bins,terms,0)
    steps,low,(n,score,ids),price,ceiling,_=frontier(
        (0,221*base,identity),optimize(Fraction(0)),optimize,221*EPS,221)
    early,late=[evaluate(bins,costs[t],ids) for t in (3,7)]
    assert score*100==221*(early*k+(100-k)*late)
    assert score>221*EPS and n==count(ids)
    return low,n,early,late,price,ceiling,ids

def main():
    assert __debug__ and sha256((HERE/'LinkagePlan.md').read_bytes()).hexdigest()==PLAN
    bins,costs=prepare(c.trial.fit(*c.trial.training()))
    old=(HERE/'registration-mix.txt').read_text().splitlines()[-1].split()[-1]
    best=np.array(list(map(int,old.split(','))))
    assert min(evaluate(bins,costs[t],best) for t in (3,7,8))>EPS
    source='prior'
    lower=-1
    print('k lower attained gap3 gap7 price ceiling')
    for k in range(101):
        lo,n,a,b,p,r,ids=one(bins,costs,k)
        print(k,lo,n,f'{float(a):.14e}',f'{float(b):.14e}',p,r)
        if lo>lower:
            lower,proof=lo,k
        if min(a,b)>EPS and n<count(best):
            best,source=ids,k
    assert lower<=count(best)
    print('bounds',lower,count(best),proof,source,','.join(map(str,best)))

if __name__=='__main__':
    main()
