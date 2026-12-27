"""Compare pairwise erasure conditions to direct projection on retained coordinates."""
from itertools import product,combinations
from pathlib import Path

CELLS=tuple(product(range(3),repeat=2))


def projections(budget):
    choices=[s for n in range(budget+1) for s in combinations(range(3),n)]
    def keep(masks):
        return [i for i,(t,j) in enumerate(CELLS) if j not in masks[t]]
    fixed=[keep([s]*3) for s in choices]
    varying=[keep(s) for s in product(choices,repeat=3)]
    return fixed,varying


def distinguish(word,keep):
    collisions=0
    for positions in keep:
        if tuple(word[i] for i in positions)==(0,)*len(positions):
            collisions+=1
    return collisions==0


def check():
    samples=[projections(k) for k in range(4)]
    once=[[i for i in range(9) if i!=lost] for lost in range(-1,9)]
    different=[False,False]
    n=0
    for word in product((0,1),repeat=9):
        columns=sum(any(word[j::3]) for j in range(3))
        peak=max(sum(word[t:t+3]) for t in (0,3,6))
        single=distinguish(word,once)
        assert single==(sum(word)>1)
        for k,(fixed,varying) in enumerate(samples):
            a=distinguish(word,fixed)
            b=distinguish(word,varying)
            assert (a,b)==(columns>k,peak>k),(word,k)
            assert a or not b
            if k==1:
                different[0]|=a!=single
                different[1]|=b!=single
            n+=1
    assert n==2048 and all(different)
    witness=(1,0,0,1,0,0,0,0,0)
    assert distinguish(witness,once)
    assert not any(distinguish(witness,group) for group in samples[1])
    return n


def trace(root):
    table=(root/'contact/ChangingLoss.md').read_text().splitlines()
    sites=(0,1,4,7,11,13)
    where=[]
    for z in ('0','−1','−2'):
        line,=[s for s in table if s.startswith('| '+z+' |')]
        _,a,b,lost=line.split('|')[1:-1]
        assert len(a.split())==len(b.split())==len(sites)
        j,=[j for j,x,y in zip(sites,a.split(),b.split()) if x!=y]
        assert j==int(lost)
        where.append(j)
    assert where==[4,0,0]
    assert len(set(where))==2
    assert '| All | 0 | 0 | 9 | 111 |' in (root/'contact/ChangingLoss.md').read_text()
    assert '34 panels of eight sites' in (root/'contact/PanelTransfer.md').read_text()
    note=(root/'article/ObservationContext.md').read_text()
    assert 'from eight to nine required sites' in note
    assert 'the three sets are {4}, {0} and {0}' in note
    assert 'all 512 binary difference patterns' in note
    assert 'article/ObservationContext.md' in (root/'PAPER.md').read_text()
    assert 'ObservationContext.md' in (root/'article/Readings.md').read_text()


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    trace(Path(__file__).resolve().parents[1])
    print('PASS',check(),'pattern and budget combinations, constrained losses and displacement example')
