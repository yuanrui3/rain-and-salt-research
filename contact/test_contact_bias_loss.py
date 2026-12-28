"""Forward state oracle with actual synthetic eligibility checks for every label."""
from pathlib import Path
from functools import lru_cache
from itertools import product
from test_contact_read import rebuild
from test_contact_bias_bounds import split
from test_witness import packet
from witness import assess

ROOT = Path(__file__).resolve().parent


def verify(z,x,d,r,shared,selected):
    assert len(x)==len(d)==13 and x[:2]==(0,0)
    assert len(set(d[:6]))==len(set(d[6:]))==1
    for t in selected:
        bias = split(d[t],10-r,shared)
        noise = split(z[t]-x[t]-d[t],r,shared)
        a,b,c,h = (i+j for i,j in zip(bias,noise,strict=True))
        assert x[t]+a-b==z[t]+c-h
    history = packet('ordinary')
    for branch in history:
        if branch['command']=='hit':
            for row in branch['rows']:
                row['level'] = 1000+x[row['time']]
    result = assess(history)['effect']
    if result[0]=='bracket':
        _,left,right,follow = result
        assert right==left+1 and follow==12-right and follow>=2
        return str(left)
    return result[0]


@lru_cache(None)
def oracle(z,question,group,window,r):
    shared = question=='shared'
    selected = set(range(13)) if window=='all' else {0,1,2,5,9}
    def differences(limit):
        values = range(-limit,limit+1)
        one = {i-j for i,j in product(values,repeat=2)}
        return {i-j for i,j in product(one,one if shared else [0])}
    offsets,residuals = differences(10-r),differences(r)
    e = max(residuals)
    assert len(residuals)==2*e+1
    segments = [range(13)] if group=='channel' else [range(6),range(6,13)]
    states = {None:((),())}
    for segment in segments:
        merged = {}
        for d in offsets:
            paths = states.copy()
            for t in segment:
                if t not in selected:
                    choices = [0,11]
                elif t<2:
                    choices = [0] if z[t]-d in residuals else []
                else:
                    center = z[t]-d
                    lo,hi = center-e,center+e
                    choices = {lo,hi,min(hi,max(lo,0))}
                paths = {(t if abs(y)>10 else last):(x+(y,),bias+(d,))
                         for last,(x,bias) in paths.items() for y in choices}
                if not paths:
                    break
            merged.update(paths)
        states = merged
    labels = set()
    for last,(x,bias) in states.items():
        if group=='channel':
            assert len(set(bias))==1
        observed = verify(z,x,bias,r,shared,selected)
        assert observed==('never' if last is None else 'censored' if last>=10 else str(last))
        labels.add(observed)
    return labels


def check():
    labels,data = rebuild()
    lines = (ROOT/'contact-bias-loss.txt').read_text().splitlines()[1:]
    table = {tuple(s[:5]):s[5:] for s in map(str.split,lines)}
    assert len(table)==len(lines)==968
    for name in labels:
        z = tuple(row[0]-row[1] for row in data[name])
        for q,g,w,r in product(('given','shared'),('channel','reset'),('all','sparse'),range(11)):
            expected = oracle(z,q,g,w,r)
            n,answer = table.pop((name,q,g,w,str(r)))
            assert len(expected)==int(n)==len(answer.split(','))
            assert expected==set(answer.split(','))
            if w=='sparse':
                assert expected>=oracle(z,q,g,'all',r)
            if g=='reset':
                assert expected>=oracle(z,q,'channel',w,r)
            if q=='shared':
                assert expected>=oracle(z,'given',g,w,r)
            if r:
                assert expected>=oracle(z,q,g,w,r-1)
    assert not table


if __name__=='__main__':
    check()
