from contrast_codec import encode,decode,blocks
from recovery_window import Transfer
from budget_codec import decode as full
from budget_contrast import classes
from budget import count
from test_budget_contrast import levels
from itertools import product


def check(n,b,h,continuations):
    expected=classes(n,b,h)
    assert sum(v-u+1 for _,_,u,v in blocks(n,b,h))==expected
    seen={}
    for i in range(count(n,b)):
        f=full(n,b,i)
        k=encode(f,b,h)
        assert 0<=k<expected
        g=decode(n,b,h,k)
        assert encode(g,b,h)==k
        for suffix in continuations:
            a,b0=suffix[f(0)],suffix[g(0)]
            assert all(suffix[f(x)]-a==suffix[g(x)]-b0 for x in range(n+1))
        seen[k]=g
    assert len(seen)==expected
    try:
        decode(n,b,h,expected)
    except ValueError:
        pass
    else:
        raise AssertionError('Unused code accepted')
    return count(n,b)


def test_example():
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    note=(root/'contact/BudgetContrast.md').read_text()
    guide=(root/'article/Evidence.md').read_text()
    pilot=(root/'contact/PilotResults.md').read_text()
    values=[]
    for name,down in [('A',5),('B',4)]:
        steps=[1]*9+[-1]*down+[0]*(7-down)
        assert len(steps)==16
        state=list(range(256))
        for d in steps:
            state=[min(255,max(0,x+d)) for x in state]
        assert state==[min(x,246)+9-down for x in range(256)]
        values.append(state)
        pairs=[(max(0,state[246]-j),max(0,state[0]-j)) for j in (0,4,5)]
        row=' | '.join(f'{a}, {b}' for a,b in pairs)
        assert f'| {name} | {row} | {pairs[-1][0]-pairs[-1][1]} |' in note
    for steps in product((-1,0,1),repeat=4):
        a,b=values
        for d in steps:
            a=[min(255,max(0,x+d)) for x in a]
            b=[min(255,max(0,x+d)) for x in b]
        assert all(y==x+1 for x,y in zip(a,b))
    for horizon,query in [(0,'immediately after the recorded sequence'),
                          (4,'after up to four more shared ticks'),
                          (5,'after up to five more shared ticks')]:
        k=classes(255,16,horizon)
        assert f'| Difference {query} | {k} | {(k-1).bit_length()} |' in guide
    for event,phrase in [('First sustained clearance','Sustained clearance began at'),
                         ('Trace eviction','The smaller queue dropped its record at'),
                         ('Last observation','retained the indentation through')]:
        line,=[s for s in pilot.splitlines() if s.startswith('| '+event+' |')]
        tick=int(line.split('|')[2].split(',')[0])
        assert f'{phrase} tick {tick}.' in guide
    assert 'neither a recovery rate nor the storage cost of a game' in guide


def test_byte():
    def level(b):
        u=bytes([*range(1,256),255])
        d=bytes([0,*range(255)])
        page={bytes(range(256))}
        for _ in range(b):
            page.update({f.translate(u) for f in page}|{f.translate(d) for f in page})
        return sorted(page)
    tables=level(16)
    assert len(tables)==525
    normalize=[bytes((j-k)%256 for j in range(256)) for k in range(256)]
    for h,expected in enumerate((108,254,373,461,511,525,525)):
        future=level(h)
        def key(f):
            return b''.join(y.translate(normalize[y[0]]) for y in (f.translate(t) for t in future))
        seen={}
        for f in tables:
            y=key(f)
            s=f.index(f[0]+1)-1
            tag=encode(Transfer(255,s,f[0],f[-1]-f[0]),16,h)
            assert seen.setdefault(y,tag)==tag
            g=decode(255,16,h,tag)
            assert key(bytes(map(g,range(256))))==y
        assert len(seen)==classes(255,16,h)==expected and set(seen.values())==set(range(len(seen)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    total=0
    for n in range(6):
        for h,suffixes in enumerate(levels(n,n+1)):
            for b in range(2*n+3):
                total+=check(n,b,h,suffixes)
    for b,h in product((0,1,16,255,510,4000),(0,1,4,5,127)):
        k=classes(255,b,h)
        assert sum(v-u+1 for _,_,u,v in blocks(255,b,h))==k
        for i in {0,k//2,k-1}:
            assert encode(decode(255,b,h,i),b,h)==i
    test_byte()
    test_example()
    print('PASS',total,'small contrast encodings and byte-cap block sizes')
