"""Certify a restricted result for any finite common light prehistory."""
from itertools import product
from settling import signals,rounded,inspect,table,gap

def audit():
    lamps=dict(signals())
    assert len(lamps)==9
    for samples in lamps.values():
        for _,n,_ in samples:
            assert rounded(n)>=34
            assert all((h+int(n)+1)//2>=34 for h in range(34,256))
        w0,w1=(row[2] for row in samples)
        assert rounded(w0)+rounded(w1)>=57
        a,b=int(w0)+1,int(w1)+1
        # Each numerator loses at most one to parity. Round the lower bound up.
        assert (57+a+b-1)//2>=57
        assert min((i+a)//2+(57-i+b)//2 for i in range(58))>=57
    for tag,samples in lamps.items():
        fixed,_,sets=inspect(samples,8,'each')
        if tag!='5/13X':
            assert all(x*fixed>0 for x in sets[1])
            continue
        assert fixed>0 and samples[0]==samples[1]
        r,n,w=samples[0]
        assert set(table(r,8,'each'))=={30,31}
        assert set(table(n,8,'each')[34:])=={34}
        assert set(table(w,8,'each'))=={28,29}
        possible={gap(a,34,c)+gap(b,34,d) for a,b,c,d in product(
            (30,31),(30,31),(28,29),(28,29)) if c+d>=57}
        assert min(possible)>0
        print(tag,'relaxed minimum',min(possible))
    print('PASS all nine strict winners preserved under the stated common histories')

if __name__=='__main__':
    assert __debug__
    audit()
