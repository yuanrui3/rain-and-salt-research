"""A supporting line for the score achievable with adjacent row mismatches."""
from registration_radius import HERE,sha256,c,np,matrices,gap,limited,EPS,Fraction

PLAN='fd5c6f4043d305a38eae2d7ca89ec14b4b810bcfc2ea07af28f458085a8e5641'

def penalize(costs,price):
    p,q=price.as_integer_ratio()
    return [(a*q+(1-np.eye(len(a),dtype=object))*p*s,q*s) for a,s in costs]

def frontier(left,right,optimize,target,limit):
    for step in range(1,limit+1):
        price=(right[1]-left[1])/(right[0]-left[0])
        assert price>0
        k,value,ids=optimize(price)
        ceiling=value-k*price
        lower=next(i for i in range(0,right[0]+1,2) if ceiling+i*price>target)
        assert ceiling>=left[1]-left[0]*price
        done=ceiling==left[1]-left[0]*price
        if value>target and k<right[0]:
            right=(k,value,ids)
        elif value<=target and k>left[0]:
            left=(k,value,ids)
        if done or lower==right[0]:
            break
    return step,lower,right,price,ceiling,ids

def main():
    assert __debug__ and sha256((HERE/'RegistrationCountPlan.md').read_bytes()).hexdigest()==PLAN
    table=c.trial.fit(*c.trial.training())
    print('s steps lower upper gap price ceiling optimizer witness')
    for t in (3,7,8):
        groups,values=matrices(*c.matched(t),table)
        costs=gap(values['table'],values['neural'],1)
        def optimize(price):
            val,ids=limited(groups,penalize(costs,price),1)
            count=int(np.count_nonzero(ids!=np.arange(221)))
            return count,221*val+price*count,ids
        base,identity=limited(groups,costs,0)
        step,lower,(upper,score,winner),price,ceiling,ids=frontier(
            (0,221*base,identity),optimize(Fraction(0)),optimize,221*EPS,221)
        print(t,step,lower,upper,f'{float(score/221):.14e}',price,ceiling,
              ','.join(map(str,ids)),','.join(map(str,winner)))

if __name__=='__main__':
    main()
