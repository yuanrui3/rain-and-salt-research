from budget import count
from budget_codec import encode,decode,join
from recovery_window import window
from test_budget import oracle
from itertools import product


def index(n,b,distances):
    valid={f for f,t in distances.items() if t<=b}
    table={}
    for k in range(count(n,b)):
        f=decode(n,b,k)
        assert encode(f,b)==k
        table[k]=tuple(f(x) for x in range(n+1))
    assert len(table)==len(valid) and set(table.values())==valid
    return table


def test_byte():
    up=bytes([*range(1,256),255])
    down=bytes([0,*range(255)])
    current={bytes(range(256))}
    pages=[]
    for b in range(18):
        by_label={}
        for k in range(count(255,b)):
            f=decode(255,b,k)
            assert encode(f,b)==k
            by_label[k]=bytes(map(f,range(256)))
        assert len(by_label)==len(current) and set(by_label.values())==current
        pages.append(by_label)
        current=current|{m.translate(up) for m in current}|{m.translate(down) for m in current}
    checked=0
    for b in range(17):
        for i,first in pages[b].items():
            for j,second in pages[16-b].items():
                merged=join(255,b,i,16-b,j)
                assert pages[16][merged]==first.translate(second)
                checked+=1
    assert checked==84447


def test():
    total=0
    for n in range(13):
        distances=oracle(n)
        for b in range(max(distances.values())+3):
            table=index(n,b,distances)
            total+=len(table)
            for k in (-1,len(table),True):
                try:
                    decode(n,b,k)
                except ValueError:
                    continue
                raise AssertionError('Invalid label')
    pairs=0
    for n in range(5):
        d=oracle(n)
        pages=[index(n,b,d) for b in range(6)]
        for (a,left),(b,right) in product(enumerate(pages),repeat=2):
            for (i,x),(j,y) in product(left.items(),right.items()):
                merged=decode(n,a+b,join(n,a,i,b,j))
                assert all(merged(p)==y[x[p]] for p in range(n+1))
                pairs+=1
    for b in (0,1,8,9,10,16,17,33,50,255,510,4000):
        for k in (0,count(255,b)//2,count(255,b)-1):
            assert encode(decode(255,b,k),b)==k
    for d in (-2,2):
        try:
            encode(window(4,[d]),1)
        except ValueError:
            continue
        raise AssertionError('Exceeded tick budget')
    print('PASS',total,'label checks and',pairs,'ordered merges')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    test_byte()
