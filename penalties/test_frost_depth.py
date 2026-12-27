"""Check exact quantization, ranking transitions and both margin tables."""
from contextlib import redirect_stdout
from io import StringIO
from math import nextafter
from pathlib import Path
import numpy as np
import frost_depth as d
import frost_margin as m


def controls():
    for b in d.DEPTHS:
        values = np.array([0.,nextafter(.5,0),.5,nextafter(.5,1),1.])
        k = 1<<(b-1)
        assert d.grid(values,b).tolist()==[0,k-1,k,k,2*k-1]
    x = np.array([10.5/255-1e-6,10.5/255+1e-6])
    assert d.grid(x,8).tolist()==[10,11] and d.grid(x,9).tolist()==[21,21]
    assert not m.certify(m.EPS,0) and m.certify(0,0)
    assert not m.certify(2*m.EPS,m.EPS)
    def fields(values):
        v = np.zeros((len(values),4,16,1))
        v[:,2,:,0] = np.asarray(values)[:,None]
        return v
    # Equal magnitude changes, sign reversal, no perturbation and exact tie boundary.
    a,b,c,e = map(fields,([1,1,1,0],[2,2,2,m.EPS],[2,2,1,0],[3,1,2,m.EPS]))
    gap,new,before,after,wide,tight = m.audit([a,b,c,e])
    assert before.tolist()==[1,1,1,0] and after.tolist()==[1,-1,1,0]
    assert wide.tolist()==tight.tolist()==[False,False,True,False]
    assert gap[0]==new[0] and gap[1]==-new[1]
    v = fields([1,2])
    assert d.drift(v)[0].tolist()==[1.,2.]


def table(article,cells):
    assert article.count('| '+' | '.join(map(str,cells))+' |')==1


def verify():
    controls()
    root = Path(__file__).parent
    depth = (root/'FrostDepth.md').read_text().splitlines()
    margin = (root/'FrostMargin.md').read_text().splitlines()
    output = StringIO()
    with redirect_stdout(output):
        d.report()
        m.report()
    lines = output.getvalue().splitlines()
    assert len(lines)==17 and lines[:2]==['continuous LL','byte_mismatches 0']
    totals = {}
    for bits,line in zip(d.DEPTHS,lines[2:11],strict=True):
        b,c,*cells = line.split()
        assert int(b)==bits and int(c)==4*(bits+8)
        rough,normal = cells[:3],cells[3:6]
        n,lost,regained,signs,lower,higher = cells[6:]
        table(depth,[b,c,'/'.join(rough),'/'.join(normal),n,
                     *['—' if v=='-' else v for v in (lost,regained)]])
        table(depth,[b,*signs,*[('no','yes')[int(v)] for v in (lower,higher)]])
        totals[b,'rough'] = 164-sum(map(int,rough))
        totals[b,'normal'] = 164-sum(map(int,normal))
        totals[b,'both'] = 164-int(n)
        if bits>8:
            assert totals[b,'both']==totals[str(bits-1),'both']+int(regained)-int(lost)
    seen = set()
    for line in lines[11:]:
        b,key,a,w,t,*maxima = line.split()
        assert (b,key) not in seen and b in ('8','16')
        seen.add((b,key))
        label = {'rough':'Roughness','normal':'Normal','both':'Both'}[key]
        assert totals[b,key]==int(a)>=int(t)>=int(w)
        table(margin,[b,label,a,w,t,int(a)-int(t)])
        if key!='both':
            table(margin,[b,label,*maxima])
    assert len(seen)==6
    print(output.getvalue(),end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
