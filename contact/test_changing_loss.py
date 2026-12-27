"""Independent graph census and explicit projections of observation sequences."""
from itertools import combinations,product
from pathlib import Path
import numpy as np
from changing_loss import baseline,panels,summary,worst,path,S
from test_transfer_panel import independent


def census(delta):
    # One bit per candidate panel. An edge links two sites that both
    # distinguish a displacement pair on at least one shared visit.
    selectors=np.arange(65536,dtype=np.uint32)
    edges={}
    for i,j in combinations(range(16),2):
        both=(1<<i)+(1<<j)
        edges[i,j]=int.from_bytes(np.packbits(selectors&both==both,bitorder='little').tobytes(),'little')
    valid=(1<<65536)-1
    for z in (-2,-1,0):
        for a,b in combinations(range(111,144),2):
            covered=0
            for offset in range(z,z+3):
                sites=np.flatnonzero(delta[:,a+offset]!=delta[:,b+offset])
                for key in combinations(sites,2):
                    covered|=edges[key]
            valid&=covered
    return set(np.flatnonzero(np.unpackbits(np.frombuffer(valid.to_bytes(8192,'little'),dtype=np.uint8),
                                            bitorder='little')).tolist())


def check_views(delta,w):
    masks={}
    ii,jj=np.triu_indices(33,1)
    for z in range(-2,3):
        for m in S:
            v=delta[[j for j in S if j!=m],111+z:144+z]
            masks[z,m]=np.all(v[:,ii]==v[:,jj],axis=0)
    best=34
    for start in (-2,-1,0):
        for drop in product(S,repeat=3):
            equal=np.logical_and.reduce([masks[start+t,j] for t,j in enumerate(drop)])
            score=33-len(set(jj[equal]))
            # First minimum in ordered traversal implements the tie rule.
            if score<best:
                best=score
                pair=tuple(int(v[equal][0])-16 for v in (ii,jj)) if score<33 else None
                saved=(score,start,drop,pair)
    assert saved==w
    count,start,missing,pair=w
    walk=path(start)
    assert walk[0]==0 and set(walk)==set(range(start,start+3))
    assert all(abs(a-b)==1 for a,b in zip(walk,walk[1:]))
    visits=tuple(missing[z-start] for z in walk)
    def view(drop):
        return np.vstack([delta[[j for j in S if j!=m],111+z:144+z]
                          for z,m in zip(walk,drop)]).T
    def classes(drop):
        return len(set(map(bytes,view(drop))))
    assert min(classes(d) for d in product(S,repeat=len(walk)))==count==classes(visits)
    if pair:
        assert np.array_equal(*view(visits)[np.array(pair)+16])
    return walk,visits


def validate(root):
    common=[]
    reference=Path(__file__).with_name('ChangingLoss.md').read_text().splitlines()
    observed=[]
    signals=[]
    choices=[]
    def show(values):
        return ' '.join(map(str,values)).replace('-', '−')
    def tab(*items):
        return '| '+' | '.join(map(str,items))+' |'
    def decision(seed,ids,prior):
        six,size,n,first=summary(ids)
        choices.append(tab(seed,prior,six,size,n,show(first)))
    for seed,rows in baseline(root).items():
        codes=np.floor(255*independent(root,seed)+.5).astype(int)
        assert np.array_equal(codes,rows)
        delta=np.diff(codes,axis=1)
        ids=census(delta)
        assert ids==panels(rows)
        common.append(ids)
        result=worst(rows)
        walk,drops=check_views(delta,result)
        decision(seed,ids,{100:9,101:39,102:48,103:0}[seed])
        observed.append(tab(seed,result[0],show(walk),show(drops),show(result[3]).replace(' ',' and ')))
        print(seed,len(ids),summary(ids),result,walk,drops)
        if seed==100:
            for z in walk:
                vectors=[delta[list(S),127+z+d].tolist() for d in result[-1]]
                only,=[j for j,x,y in zip(S,*vectors) if x!=y]
                assert only==drops[walk.index(z)]
                signals.append(tab(show([z]),*map(show,vectors),only))
    shared=set.intersection(*common)
    decision('All',shared,0)
    assert [line for line in reference if line.startswith(('| 0 ','| −','| 10','| All '))]==signals+observed+choices
    print('All',len(shared),summary(shared))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    validate(Path(__file__).resolve().parents[1])
