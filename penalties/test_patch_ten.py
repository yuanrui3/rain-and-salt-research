"""Check which storms contributed to the roughness sign reversal."""
from pathlib import Path


def check(text,rows):
    table = {s[1]:s[2:] for s in rows if s[0]=='rough_order'}
    counts = list(map(int,table['counts']))
    a,b = map(float,table['parts'])
    x,k,c = map(float,table['change'])
    assert x>0 and k>x and a<c<0<b and abs(a+b-c)<1e-14
    assert f'[{counts[6]} of {sum(counts)} pairs](../penalties/PatchCancellation.md)' in text
    assert f'decrease of {-a*1e6:.2f} millionths' in text
    assert f'increase of {b*1e6:.2f} millionths' in text


if __name__=='__main__':
    root = Path(__file__).resolve().parent
    text = (root.parent/'article/ShortPaper.md').read_text().split('### Which quantity improved?')[1].split('\n\n')[1]
    rows = [s.split() for s in (root/'patch-cancellation.txt').read_text().splitlines()]
    check(text,rows)
    for token in ('10 of 164','52.12','36.75'):
        try:
            check(text.replace(token,'?'),rows)
        except AssertionError:
            continue
        raise AssertionError(token)
