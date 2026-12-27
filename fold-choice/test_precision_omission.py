"""Guard the denominators and overlap claims in the three reader tables."""
from pathlib import Path
from decimal import Decimal as D


def audit(root):
    rows=(root/'precision-omission.txt').read_text().splitlines()
    text=(root/'PrecisionOmission.md').read_text()
    for i,(unit,n,title) in enumerate([
        ('combination',64,'Draw and partition, allowing any omitted pair'),
        ('deletion',10496,'Draw, partition and omitted pair'),
        ('index',164,'Omitted pair, allowing any draw and partition')],1):
        name,a,b,c,d,u,ratio=rows[i].split()
        assert name==unit
        counts=list(map(int,(a,b,c,d)))
        assert sum(counts)==n and sum(counts[1:])==int(u)
        assert abs(D(d)/D(u)-D(ratio))<=D('.0000005')
        line='| '+title+' | '+''.join(f'{v:,} | ' for v in counts)+f'{d}/{u} |'
        assert line in text.splitlines()
    assert rows[-1]=='shared_channel 7 disjoint_channels 5'
    assert 'Seven of those twelve' in text and '12 of 303' in text
    other=(root/'FeatureOmit.md').read_text()
    log=(root/'feature-omit.txt').read_text().splitlines()
    offset=next(i for i,v in enumerate(log) if v.startswith('metric '))
    titles=['Thickness','Eight-bit roughness','Eight-bit normal','Continuous roughness',
            'Continuous normal','Either eight-bit channel','Either continuous channel']
    for title,row in zip(titles,log[offset+1:offset+8],strict=True):
        assert '| '+title+' | '+' | '.join(row.split()[1:4])+' |' in other.splitlines()
    assert log[-2:]==['0 22 10 0','1 0 8 24']
    assert '24 kept that pattern' in other and '22 never did' in other
    sweep=(root/'FeatureDraw.md').read_text().splitlines()
    rows=(root/'feature-draw.txt').read_text().splitlines()
    for k,row in enumerate(rows[65:69]):
        _,p,b,c=row.split()
        assert int(p)==k
        assert f'| {p if k else "Original"} | {b}/16 | {c}/16 |' in sweep
    for title,row in zip([t+' drift' for t in titles[:5]]+['Absolute contrast error'],rows[70:76],strict=True):
        _,low,ties,high,mixed,*shares=row.split()
        assert ties=='0'
        line='| '+' | '.join([title,low,high,mixed]+[f'{D(x):.1%}' for x in shares])+' |'
        assert line in sweep,line


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
