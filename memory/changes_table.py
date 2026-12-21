"""Verify cut-rank witnesses by a sweep over sorted readings."""
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent


def replay(nights,path):
    by_value = {}
    for i,night in enumerate(nights):
        for order,pair in enumerate(night):
            for step,value in enumerate(pair):
                by_value.setdefault(value,[]).append((i,order,step))
    assert set(path)<=set(range(1,len(by_value))) and path==sorted(set(path))
    labels = {}
    k = 0
    for pos,(_,members) in enumerate(sorted(by_value.items())):
        k += int(pos in path)
        for item in members:
            labels[item] = k
    moved = Counter()
    for i in range(len(nights)):
        for s in (0,1):
            assert labels[i,0,s]!=labels[i,1,s]
        for arm in (0,1):
            v = abs(labels[i,arm,1]-labels[i,arm,0])
            if v:
                moved[i,arm] = v
    return k,len(moved),len({x for x,_ in moved}),sum(moved.values()),max(moved.values(),default=0)


def table(nights,lines):
    assert lines[0]=='budget cuts changes nights total_jump largest_jump cut_ranks'
    assert lines[2]=='27 infeasible'
    cases = ('earlier','27','28','29','30','31','free')
    results = {}
    data = ['| Cut budget | Cuts used | Changing histories | Nights affected | Total movement | Largest jump |',
            '|---|---:|---:|---:|---:|---:|']
    prior = (26,28)
    for key,line in zip(cases,lines[1:],strict=True):
        if key=='27':
            data.append('| 27 | infeasible | — | — | — | — |')
            continue
        name,*fields,encoded = line.split()
        assert name==key
        path = list(map(int,encoded.split(',')))
        values = tuple(map(int,fields))
        assert replay(nights,path)==values
        k,n,*_ = values
        if key=='earlier':
            assert values[:3]==(28,26,26)
        else:
            assert 28<=k and (key=='free' or k<=int(key))
            assert (n,k)<=prior
            if n==prior[0] and key!='28':
                assert k==prior[1]
            if key!='28' and n<prior[0]:
                assert k>(31 if key=='free' else int(key)-1)
        prior = n,k
        results[name] = values
        label = {'free':'Unrestricted','earlier':'Earlier cuts'}.get(key,key)
        data.append('| '+label+' | '+' | '.join(fields)+' |')
    return results,'\n'.join(data)


if __name__=='__main__':
    from stable_score import load
    print(table(load(HERE.parent,512)[0],(HERE/'changes.txt').read_text().splitlines())[1])
