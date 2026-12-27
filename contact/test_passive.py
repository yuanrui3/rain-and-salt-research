"""Second count from confined trajectories and independent five-site projections."""
from itertools import combinations
from passive import PANELS,UP,study,tables,Path


def projections(rows,a,b):
    # Score every five-site projection once, then delete each site.
    words=[tuple(tuple(row[z+1]-row[z] for z in range(i-a,i+b+1)) for row in rows)
           for i in range(111,144)]
    passing={s for s in combinations(range(16),5)
             if len({tuple(w[i] for i in s) for w in words})==33}
    return {s for s in combinations(range(16),6) if all(sub in passing for sub in combinations(s,5))}


def confined(a,b,t):
    if a<0 or b<0:
        return 0
    mass=[int(i==0) for i in range(-a,b+1)]
    for _ in range(t):
        padded=[0]+mass+[0]
        mass=[sum(padded[i:i+3]) for i in range(len(mass))]
    return sum(mass)


def validate(root):
    mode,bits,_,rows=next(tables(root))
    assert (mode,bits)==('neural',8)
    counts,valid,span,ok=study(rows)
    assert span==2 and len(ok)==9 and ok[0]==UP
    assert len(PANELS)==8008
    for ab in ((0,0),(0,1),(1,0),(0,2),(1,1),(2,0)):
        winners=projections(rows,*ab)
        assert winners=={s for s,v in zip(PANELS,valid[ab]) if v}
        assert len(winners)=={(0,2):10,(1,1):10,(2,0):11}.get(ab,0)
    report=Path(__file__).with_name('Passive.md').read_text()
    assert '0, 1, 4, 7, 11 and 13' in report and PANELS[UP]==(0,1,4,7,11,13)
    assert '| 0, 1, 2 | 10 |' in report and '| −1, 0, 1 | 10 |' in report and '| −2, −1, 0 | 11 |' in report
    for t,c in enumerate(counts):
        independent={}
        for a in range(t+1):
            for b in range(t+1-a):
                n=confined(a,b,t)-confined(a-1,b,t)-confined(a,b-1,t)+confined(a-1,b-1,t)
                if n:
                    independent[a,b]=n
        assert independent==dict(c)
        assert sum(n for ab,n in c.items() if sum(ab)<2)==2**(t+1)-1
        if t in (2,4,8,16):
            scores=sum(n*valid[ab] for ab,n in c.items())
            bound=3**t-2**(t+1)+1
            assert scores[UP]==scores.max()==bound
            assert [i for i,num in enumerate(scores) if num==bound]==ok.tolist()
            assert f'| {t} | {3**t} | {scores[UP]} | {bound} | {len(ok)} |' in report
            print(t,bound,3**t,len(ok),PANELS[UP])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
