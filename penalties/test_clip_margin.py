"""Measure separation within every open sign region of the gain sweep."""
from math import sqrt
from margin_inputs import recover
from margin_regions import windows,decide,F,value,separated
from clip_margin import fixtures
from test_clip_region import alternate,np


def independent(j,gain,ref,arms):
    cap = 1/gain
    t = np.minimum(ref,cap)
    out = []
    for y in arms:
        a,b,c,d = np.minimum(y,cap).transpose(1,0,2,3)
        u,v = t.transpose(1,0,2,3)
        pairs = [(a,b),(c,d),(a,d),(c,b)]
        selected = [pairs[:2],pairs,pairs[2:]][j]
        out.append(np.sqrt(np.mean([(w-z-(u-v))**2 for w,z in selected])))
    return out[0]-out[1]


def run(article):
    fixtures()
    ref,arms = alternate()
    table = [line.strip('|').split(' | ') for line in article.splitlines()
             if line.startswith('| ') and ' | 10⁻' in line and ' | Gain | ' not in line]
    assert len(table)==23
    rows = iter(table)
    for j,(unit,den,parts,roots) in enumerate(recover()):
        decisions = []
        for i,blocks in reversed(list(windows(parts,roots))):
            if i%2:
                assert decide(blocks,F(den,10**20)) is False
                continue
            status = []
            hits = []
            for k in (10,8,6):
                h2 = F(den,10**(2*k))
                t = decide(blocks,h2)
                if t is None:
                    status.append('?')
                elif t is False:
                    status.append('0')
                else:
                    p,q = next((p,q) for l,r,p,q in blocks if l<=t<=r)
                    a,b = value(p,t),value(q,t)
                    assert separated(a,b,h2)
                    delta = sqrt(a/den)-sqrt(b/den)
                    g = float(unit/t)
                    other = independent(j,g,ref,arms)
                    assert abs(other-delta)<1e-12 and abs(other)>10.**(-k)
                    hits.append((g,delta))
                    status.append('1')
            name,index,threshold,gain,signed = [s.strip() for s in next(rows)]
            assert name==('Matched','Independent','Opposite')[j] and int(index)==len(decisions)+1
            assert ''.join(status)=={'10⁻¹⁰':'100','10⁻⁸':'110','10⁻⁶':'111'}[threshold]
            probe = unit/F(gain)
            assert blocks[0][0]<probe<blocks[-1][1]
            p,q = next((p,q) for l,r,p,q in blocks if l<=probe<=r)
            k = (10,8,6)[len(hits)-1]
            assert separated(value(p,probe),value(q,probe),F(den,10**(2*k)))
            delta = independent(j,float(gain),ref,arms)
            assert abs(delta)>10.**(-k)
            assert abs(delta-float(signed))<=1e-14+abs(delta)*1e-6
            decisions.append(status)
            witness = '%.12f %.12e'%hits[-1] if hits else '-'
            print(j,len(decisions),''.join(status),witness)
        assert len(decisions)==len(roots)+1
        for k,column in zip((10,8,6),zip(*decisions)):
            print('total',j,k,column.count('1'),column.count('0'),column.count('?'))


if __name__=='__main__':
    from pathlib import Path
    run(Path(__file__).with_name('ClipMargin.md').read_text())
