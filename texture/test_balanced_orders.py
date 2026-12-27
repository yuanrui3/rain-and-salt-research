from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from balanced_orders import envelope, load

corners = list(combinations(range(8),4))
eps = F(1,10**12)


def check(rows):
    a,h,b,high = envelope(rows)
    grid = [F(i,8) for i in (0,1,2,4)]
    if b is not None:
        grid.append(b)
    for radius in grid:
        def cost(subset):
            return sum((1+sign*2*radius)*r+(1-sign*2*radius)*c
                       for sign,(r,c) in zip([1 if i in subset else -1 for i in range(8)],rows))/16
        values = [cost(s) for s in corners]
        assert min(values)==a-radius*h and max(values)==a+radius*h==cost(high)
        assert (max(values)<-eps)==(b is None or radius<b)
        if radius==b and b>0:
            assert max(values)==-eps
    return [sum(pair[int(i not in s)] for i,pair in enumerate(rows))/8 for s in corners]


def fixtures():
    for v in (-2*eps,-eps,F(0),eps):
        check([(v,v)]*8)
    for spread in (eps,2*eps,4*eps,12*eps):
        check([(-2*eps+spread,-2*eps)]*4+[(-2*eps-spread,-2*eps)]*4)
    try:
        envelope([(F(0),F(0))]*7)
    except ValueError:
        pass
    else:
        raise AssertionError("accepted missing tile")


def evidence():
    text = Path(__file__).with_name("BalancedOrders.md").read_text()
    data = load()
    costs = {o:check(rows) for o,rows in data.items()}
    assert len(costs)==16 and len(corners)==70
    risky = [k for k,v in costs.items() if max(v)>=-eps]
    assert risky==[(3,0),(0,1),(1,3),(2,3),(3,3)]
    for x,y in risky:
        key = (x,y)
        _,_,b,_ = envelope(data[key])
        top = max(costs[key])*10**6
        assert f"| {key} | {float(b):.6f} | {float(top):+.6f} |" in text
    b,key = min((envelope(data[k])[2],k) for k in risky)
    assert key==(0,1) and f"{b.numerator} / {b.denominator}" in text
    assert F(3,10)<b<F(32,100)
    def names(subset):
        return tuple(i+72814 for i in subset)
    a,h,_,high = envelope(data[key])
    assert names(high)==(72815,72816,72820,72821)
    assert a+F(32,100)*h>eps
    wins = [sum(row[j]<-eps for row in costs.values()) for j in range(70)]
    assert [wins.count(w) for w in (14,15,16)]==[1,18,51]
    j = wins.index(14)
    assert names(corners[j])==(72816,72818,72820,72821)
    for o,reported in zip([(0,1),(1,3)],["+0.012368","+0.069288"]):
        assert f"{float(costs[o][j]*10**6):+.6f}"==reported and reported in text
    # A separating weighted average for every triple of susceptible origins.
    letters = dict(zip("ABCDE",risky))
    for triple in combinations("ABCDE",3):
        if triple==("A","B","C"):
            weights = dict(A=3,B=7,C=7)
            bound = F("-0.00008")
        else:
            pair = next(k for k in ("AD","AE","CD","CE","DE") if set(k)<=set(triple))
            weights = dict.fromkeys(pair,1)
            bound = F("-0.007")
        maximum = max(sum(w*costs[letters[k]][i] for k,w in weights.items())
                      for i in range(70))/sum(weights.values())
        assert maximum<bound/10**6<-eps
        # Also maximize the combined objective directly by sorting its slopes.
        combined = [tuple(sum(w*data[letters[k]][i][j] for k,w in weights.items())
                          /sum(weights.values()) for j in range(2)) for i in range(8)]
        avg,spread,_,_ = envelope(combined)
        assert maximum==avg+spread/2
    print("PASS 70 assignments, 16 envelopes, first tie, 10 triple bounds and sharp 14-win witness")


if __name__=="__main__":
    fixtures()
    evidence()
