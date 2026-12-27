"""Check the reported counts and phase widths against the three archives."""
from pathlib import Path
from fractions import Fraction as F


def audit(root):
    def read(path):
        return [s.split() for s in (root/path).read_text().splitlines()]
    text=(root/'CoarseBlend.md').read_text()
    coarse=read('coarse-blend.txt')
    byname={tuple(r[:2]):r[2:] for r in coarse[1:13]}
    for key,label in [('wet','Wet first'),('dry','Dry first')]:
        counts=[int(byname[key,name][0]) for name in ['thickness','raw','byte','rough','normal']]
        assert counts[2:]==[0,0,0]
        assert f'| {label} | 164 | {counts[0]} | {counts[1]} | 0 | 0 of 2,624 |' in text
    assert coarse[13][1:]==coarse[14][1:]
    assert all(float(r[-1])>1e-11 for r in coarse[-4:])
    offset=read('coarse-offset.txt')
    widths={}
    for row,exact in zip(offset[4::2],offset[5::2],strict=True):
        assert exact[1]==row[0]
        z,l,r,i=map(F,exact[2:])
        assert l<=F(1,2)<r and r-l<=z<=1
        assert (1-z)<=i<=int(row[6])*(1-z)
        assert all(abs(float(x)-float(y))<2e-16 for x,y in zip((z,l,r,i),row[3:6]+row[7:],strict=True))
        widths[row[0]]=1-z
    assert f'{float(widths["byte"]):.2%}' in text
    assert widths['open']==widths['either']==F(1671,2**52)
    rows=read('coarse-exact.txt')[1:]
    assert len(rows)==4
    opened=vanished=closed=unequal=0
    for name,flag,*v in rows:
        n,frozen,depth,raw,stored,gone,hidden=map(int,v[:7])
        assert stored-gone==raw-hidden
        if flag=='1':
            assert n==frozen and raw==depth==0
            opened+=n
            vanished+=gone
        else:
            closed+=n
            unequal+=raw
    assert (opened,vanished,closed,unequal)==(185,51,143,6)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).parent)
