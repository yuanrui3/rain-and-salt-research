"""Finite worst-case timing substitutions on archived joint choices."""
from fractions import Fraction as F
from hashlib import sha256
from schedule_oracle import HERE,FITS,collect

PLAN = 'ca22e104f7019262d3f4d9d50f6e7392648765b9eb89fde581a36056883e8568'
TOL = F(1,10**9)


def records():
    data = collect()
    lines = (HERE/'schedule-oracle-joint.txt').read_text().splitlines()
    for arm in FITS:
        row, = [r.split() for r in lines if r.startswith(arm+' pair ')]
        late = [] if row[-1]=='-' else list(map(int,row[-1].split(',')))
        assert late==sorted(set(late)) and all(0<=i<164 for i in late)
        chosen = [int(i in late) for i in range(164)]
        costs,den = [],[]
        for j in (2,3):
            a,b = data[arm][j],data['coarse'][j]
            assert (b[:,0]==b[:,1]).all() and len(b)==164
            den.append(sum(F(float(t)) for t in b[:,0]))
            costs.append([tuple(F(float(x))-F(float(y)) for x,y in zip(u,v,strict=True))
                          for u,v in zip(a,b,strict=True)])
        yield arm,costs,den,chosen,row


def attack(pairs,policy):
    before = sum(v[j] for v,j in zip(pairs,policy,strict=True))
    moves = [v[1-j]-v[j] for v,j in zip(pairs,policy)]
    indices = sorted(range(len(moves)),key=lambda i:(-moves[i],i))
    worst = [before]
    for i in indices:
        worst.append(worst[-1]+max(0,moves[i]))
    return moves,indices,worst


def first(curve):
    n = len(curve)-1
    return next((i for i,z in enumerate(curve) if z>=-n*TOL),n+1)


def summarize(costs,den,policy,row):
    n = len(policy)
    fixed = [attack(v,policy) for v in costs]
    best = [attack(v,[int(b<a) for a,b in v])[2] for v in costs]
    lower = max(curve[0]/d for curve,d in zip(best,den))
    score = max(entry[2][0]/d for entry,d in zip(fixed,den))
    assert lower<=score and abs(score-F(row[4]))<F(1,10**11)
    assert abs(lower-F(row[5]))<F(1,10**11)
    assert all(abs(fixed[j][2][0]/n-F(row[2+j]))<F(1,10**11) for j in [0,1])
    active = sum(any(m[i] for m,_,_ in fixed) for i in range(n))
    wins = sum(all(w[0]+m[i] < -n*TOL for m,_,w in fixed) for i in range(n))
    fail,j = min((first(w),j) for j,(_,_,w) in enumerate(fixed))
    universal = min(map(first,best))
    assert fail<=universal
    ids = fixed[j][1][:fail] if fail<=n else []
    witness = [(w[0]+sum(m[i] for i in ids))/n for m,_,w in fixed]
    assert (max(witness)>=-TOL)==(fail<=n)
    binding = '+'.join(key for key,w,d in zip(['rough','normal'],best,den) if w[0]/d==lower)
    return [binding,int(score==lower),f'{float(score-lower):.12e}',active,wins,fail,universal,
            ','.join(map(str,ids)) or '-',*(f'{float(t):.12e}' for t in witness),
            *(f'{float(max(w[k] for w in best)/n):.12e}' for k in (0,1))]


def main():
    assert __debug__ and sha256((HERE/'ScheduleFaultPlan.md').read_bytes()).hexdigest()==PLAN
    print('fit channel exact excess active wins_at_one loss_at upper witness rough normal bound_zero bound_one')
    for name,*args in records():
        print(name,*summarize(*args))


if __name__=='__main__':
    main()
