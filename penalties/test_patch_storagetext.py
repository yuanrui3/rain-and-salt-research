"""Check compression and paired-response statements against reports."""
from pathlib import Path


def verify(text,root):
    def read(name):
        return [r.split() for r in (root/f'patch-{name}.txt').read_text().splitlines()]
    slope = {(m,k):float(fields[1]) for m,k,b,*fields in read('slope') if b=='8'}
    for m in ('neural','reference'):
        assert slope[m,'s8']<slope[m,'xyz']
    assert f"from {slope['neural','xyz']:.5f} to {slope['neural','s8']:.5f}" in text
    assert '24 bits instead of 32' in text and 'logical widths' in text
    for m in ('neural','reference'):
        data = {(k,s):list(map(float,row)) for tag,k,w,s,*row in read('zero') if tag==m and w=='0.21'}
        for i in (1,2,4,5):
            assert min(data,key=lambda x:data[x][i])==('slope','signed' if i==1 else 'unsigned')
    assert 'Unsigned slopes minimized peak error' in text and 'frost-free code' in text
    reports = {(m,int(start),k):list(map(float,vals)) for m,g,start,k,*vals in read('effects') if g=='actual'}
    for m in ('neural','reference'):
        for start in (0,1):
            x,y,c = (reports[m,start,k] for k in ('signed','unsigned','counts'))
            assert x[0]<y[0] and sum(c)==164
            assert (x[2]>y[2])==(m=='reference' and start==1)
            assert y[4]>x[4]
    assert 'simulated training histories' in text
    for k in ('signed','unsigned'):
        assert f"{reports['reference',1,k][2]:.6f} for {k} slopes" in text
    assert '164 pairs' in text and 'analytic material without that light' in text
    assert 'did not occur on the neural material' in text


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    paper = (root.parent/'PAPER.md').read_text()
    title = '**How many bits do the lighting inputs need?**'
    assert paper.count(title)==1
    text = paper.split(title)[1].split('**Allowing one mismatch.**')[0]
    verify(text,root)
    for s in ('24 bits','0.07755','frost-free code','0.005153','simulated training histories'):
        try:
            verify(text.replace(s,'?'),root)
        except AssertionError:
            continue
        raise AssertionError(s)
