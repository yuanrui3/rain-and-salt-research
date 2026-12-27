"""Link each passing row to its three normal and three roughness scores."""
from decimal import Decimal as D
from pathlib import Path


def verify(root):
    def rows(name):
        return [s.split() for s in (root/name).read_text().splitlines()]
    endpoints=rows('blend-endpoint.txt')
    coarse=[D(r[i]) for r in endpoints[2:4] for i in (2,3,5)]
    old=rows('joint-budget.txt')[2:]
    assert len(old)==5 and all(r[-1]=='open' for r in old)
    passing={tuple(r[:3]):r for r in rows('normal-pair.txt')[1:]}
    assert set(passing)=={tuple(r[:3]) for r in old if r[-2]=='pass'}
    assert len(passing)==3
    text=(root/'NormalPair.md').read_text()
    for raw,r in zip(old,rows('budget-audit.txt')[1:],strict=True):
        assert r[:3]==raw[:3]
        assert abs(D(raw[4])-D(r[3]))<D('1e-11')
        if r[-1]=='excluded':
            assert D(r[3])>coarse[2]
            continue
        row=passing[tuple(r[:3])]
        gain=min(a-D(b) for a,b in zip(coarse,r[4:7]+row[6:9],strict=True))
        assert gain>D('1e-9') and abs(gain-D(r[7]))<D('2e-15')
        assert abs(gain-D('1e-9')-D(r[8]))<D('2e-15')
        name={'main':'Lower','both':'Higher'}[r[2]]
        label=[*r[:2],name,*row[4:6],f'{gain*1000000:.3f}']
        assert '| '+' | '.join(label)+' |' in text.splitlines()
    assert 'Three of 128' in (root/'JointBudget.md').read_text()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(Path(__file__).parent)
