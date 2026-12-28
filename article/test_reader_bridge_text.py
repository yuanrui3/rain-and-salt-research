"""Cross-check the text and the SVG against the released rows."""
from decimal import Decimal as D
from xml.etree import ElementTree as ET
from reader_bridge_plot import plot,HERE

def check(text,lines,svg):
    assert svg==plot(lines)+'\n'
    tree=ET.fromstring(svg)
    ns='{http://www.w3.org/2000/svg}'
    bars={v.get('id'):v for v in tree.iter(ns+'rect') if v.get('id')}
    assert len(bars)==6
    labels=[v.text for v in tree.iter(ns+'text')]
    rows=[line.split() for line in lines[1:37]]
    for j,(prefix,cov) in enumerate([('10','fixed'),('0','fixed'),('0','matched')]):
        for i,mode in enumerate(['reference','neural']):
            row,=[v for v in rows if v[:4]==['0',prefix,cov,mode]]
            val=D(row[6])*10**6
            assert abs(D(bars[f'bar-{j}-{i}'].get('width'))-val*D('5.25'))<=D('.000005')
            assert f'{val:.2f}' in labels and f'{D(row[4])*1000:.6f}' in labels
            if j==0:
                assert f'{val:.2f}' in text
        assert f'{D(row[4])*1000:.6f}' in text
    stats={}
    for r in [s.split() for s in lines[38:]]:
        stats[tuple(r[:3])]=tuple(map(D,r[3:]))
    assert len(stats)==18
    for dt,group in [('0','Continuous'),('2','2 s')]:
        for k,title in [('prefix','Forecast prefix'),('coverage','Forecast coverage'),('target','Target material')]:
            x,y,z=[stats[dt,k,c][0] for c in ('ice','rough','normal')]
            entry=f'| {group} | {title} | {1000*x:.6f} | {10**6*y:.3f} | {10**6*z:.3f} |'
            assert entry.replace('-','−') in text
    _,lo,hi=stats['0','target','normal']
    assert f'from {-hi*10**6:.2f} to {-lo*10**6:.2f}' in text
    assert all(hi<stats['0',key,'normal'][1] for key in ('prefix','coverage'))
    assert D(rows[24][6])>2*D(rows[30][6])
    assert 'No physical update changed' in text

if __name__=='__main__':
    assert __debug__
    text=(HERE/'ReferenceBridge.md').read_text()
    lines=(HERE/'reader-bridge.txt').read_text().splitlines()
    svg=(HERE/'reader-bridge.svg').read_text()
    check(text,lines,svg)
    for k,a,b in [(0,'−39.079','−39.078'),(1,lines[2],lines[1]),(2,'bar-1-1','bar-1-2')]:
        args=[text,lines.copy(),svg]
        if k==1:
            args[1][2]=b
        else:
            args[k]=args[k].replace(a,b)
        try:
            check(*args)
        except AssertionError:
            continue
        raise AssertionError('bad report passed')
