"""Tie the short account of highlight drift to its original metrics."""
from pathlib import Path


def verify(text,root):
    def report(name):
        return [row.split() for row in (root/f'patch-{name}.txt').read_text().splitlines()]
    high,low,coarse,paired,omit = report('drift')[:5]
    for row,key in zip((high,low,coarse,paired,omit),('both','main','coarse','paired','omit')):
        assert row[:3]==['float','0',key]
    assert f'from {float(low[3]):.5f} to {float(high[3]):.5f} RMS' in text
    assert float(omit[3])>0 and 'after removing any one storm' in text
    assert all(float(coarse[i])<min(float(high[i]),float(low[i])) for i in (3,4))
    assert 'lower drift and lower contrast error' in text
    a,b,c = map(int,paired[3:])
    assert f'{a+b+c} synthetic training pairs' in text
    assert f'in {c} pairs and a smaller effect in {a}, with {b} ties' in text
    assert '33 light directions' in text and 'simultaneous mixture' in text
    evidence = report('support')
    assert len(evidence)==39 and all(row[-1]=='complete' for row in evidence[33:36])
    assert evidence[-3][0]=='4' and evidence[-3][4]=='witness'
    assert max(map(float,evidence[-2][1:]))>.999
    v = -float(evidence[-1][1])*1e12
    assert 1<v<1.001 and f'{v:.5f} × 10⁻¹²' in text
    for phrase in ('four-light counterexample','99.9%','three or fewer','no demonstrated visual significance'):
        assert phrase in text
    for name in ('Drift','Mixture','Support'):
        assert f'penalties/Patch{name}.md' in text


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    title = '**Does the change in normals and roughness reach the highlight?**'
    paper = (root.parent/'PAPER.md').read_text()
    assert paper.count(title)==1
    text = paper.split(title)[1].split('**Allowing one mismatch.**')[0]
    verify(text,root)
    for phrase in ('0.04298','136 ties','four-light counterexample','1.00032','no demonstrated visual significance'):
        try:
            verify(text.replace(phrase,'?'),root)
        except AssertionError:
            continue
        raise AssertionError(phrase)
