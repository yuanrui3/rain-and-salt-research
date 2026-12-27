"""Validate archived signs, optimality gaps and the limits of feasibility."""
from decimal import Decimal as D
from pathlib import Path


def audit(root):
    def rows(name):
        return [r.split() for r in (root/name).read_text().splitlines()]
    threshold=[D(r[i])-D('1e-9') for r in rows('blend-endpoint.txt')[2:4] for i in (2,3,5)]
    first=rows('shared-order.txt')[1:]
    second=rows('storm-score.txt')[1:]
    assert len(first)==3
    survivors={}
    for a,b in zip(first,second,strict=True):
        assert a[:3]==b[:3] and a[-4:]==['1','1','1','unresolved']
        assert all(D(x)<y for x,y in zip(a[3:6],threshold[:3],strict=True))
        scores=list(map(D,b[3:6]))
        assert all(D(x)<=y+D('1e-14') for x,y in zip(a[3:6],scores,strict=True))
        low,high=map(D,b[6:8])
        support=list(map(D,b[8:11]))
        assert abs(low-high)<D('1e-11') and abs(sum(support)-1)<D('1e-13') and min(support)>=0
        assert abs(max(x-y for x,y in zip(scores,threshold[:3],strict=True))-high)<D('1e-14')
        if b[-1]=='rough_pass':
            assert high< -D('1e-11')
            survivors[tuple(b[:3])]=scores
        else:
            assert low>D('1e-11') and b[-1]=='excluded'
    assert len(survivors)==2
    log=iter(rows('storm-normals.txt'))
    for key,scores in survivors.items():
        assert next(log)==['fit',*key]
        all_scores=list(map(D,next(log)[1:]))
        assert all_scores[:3]==scores
        floor=list(map(D,next(log)[1:]))
        assert all(x<=y for x,y in zip(floor,all_scores[3:],strict=True))
        if next(log)==['initial_pass']:
            assert all(x<y-D('1e-11') for x,y in zip(all_scores,threshold,strict=True))
        else:
            assert next(log)==['unresolved']
            assert all_scores[-1]>threshold[-1]
    assert not list(log)
    assert rows('storm-repair.txt')==[['unresolved']]
    paper=(root/'StormChoice.md').read_text()
    for b,label in zip(second,['Unresolved','Pass','Excluded'],strict=True):
        name='Lower' if b[2]=='main' else 'Higher'
        value=f'{D(b[7])*1000000:+.3f}'.replace('-','−')
        assert '| '+' | '.join([*b[:2],name,value,label])+' |' in paper.splitlines()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
