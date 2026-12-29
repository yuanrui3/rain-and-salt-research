"""Independent dynamic enumeration by the number of observations at each input."""
from response import histogram_counts,action

values=(3,4,5,6,7,8,9,10,9,8,7)


def check(n):
    # Each terminal multiplicity counts distinct input multisets, not permutations.
    start=(0,)*11
    states={start:1}
    for x,s in enumerate(values):
        single=tuple(int(t<s) for t in range(11))
        assert tuple(histogram_counts([x]))==single
        nxt={}
        for vector,mult in states.items():
            for k in range(n-vector[0]+1):
                v=tuple(a+k*b for a,b in zip(vector,single))
                nxt[v]=nxt.get(v,0)+mult
        states=nxt
    final={v:m for v,m in states.items() if v[0]==n}
    medians=set()
    for vector in final:
        choices=[]
        for k in vector:
            payoffs={0:0,1:k-(n-k),-1:n-k-k}
            optimal=max(payoffs,key=payoffs.get)
            assert optimal==action(k,n)
            choices.append(optimal)
        lower=choices.count(1)
        upper=len(choices)-choices.count(-1)
        medians.add((lower,upper))
    assert medians=={(a,b) for a in range(3,11) for b in range(a,11) if n%2==0 or a==b}
    return sum(final.values()),len(final),len(medians)


if __name__=='__main__':
    assert __debug__
    assert check(5)==(3003,792,8)
    assert check(6)==(8008,1716,36)
    # Equal average of the middle scores can conceal a tie.
    rows=([0,0,1,3,7,7],[0,0,2,2,7,7])
    assert [action(tuple(histogram_counts(r))[4],6) for r in rows]==[0,1]
    print('PASS multiplicities, action vectors and middle-score tie')
