"""Verify the single-sweep article against its three archived reports."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def table(name):
    return [s.split() for s in (ROOT/name).read_text().splitlines()]


def main():
    rows = table('pond-pairing.txt')[1:]
    assert len(rows)==44
    for policy,frost,name,other,*v in rows:
        if other=='rms':
            if policy=='read' and name in ('FF','RR','average'):
                assert float(v[4])==0
            continue
        for counts in v[-2:]:
            assert sum(map(int,counts.split('/')))==164
        if policy=='commit':
            if other=='average':
                assert float(v[3])>0
            elif frost=='raw':
                assert float(v[4])<0
            else:
                assert max(map(float,v[:3]))<0<float(v[4])
    swap = table('pond-swap.txt')[1:]
    assert len(swap)==8
    for frost,m,c,base,k,before,after,best,r,span in swap:
        assert float(base)<0
        if frost=='byte':
            assert k=='4' and float(before)<0<float(after)
            assert r=='57' and round(float(span),2)==33.51
        else:
            assert k=='none' and float(best)<0
    joint = table('pond-joint.txt')
    assert joint[2]==['shorten','11','37','73','155']
    assert joint[3]==['lengthen','33','42','119','135']
    assert joint[4][1:]==[r[6] for r in swap[:4]]
    assert joint[5][1]=='57' and joint[5][-1]=='21'
    assert min(map(float,joint[8][1:]))>1e-18
    print('PASS matched directions, paired reversals and humidity ranks')


if __name__=='__main__':
    main()
