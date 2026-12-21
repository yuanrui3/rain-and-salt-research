"""Recompute the visit report from emitted bytes, without the scoring module."""
from io import BytesIO
from math import fsum, sqrt
from pathlib import Path
import numpy as np
from normal_pair import read_field
from pair_audit import layouts
from pair_reader import field
from visit_stream import encode

HERE = Path(__file__).resolve().parent
METHODS = ('Independent','Commit','Preview','Clear')
SAMPLES = {'Early':[2,3,8,14],'Late':[2,7,8,14]}


def integers(raw, pos, count):
    # Exact scale as an integer in units of the smallest binary32 subnormal.
    head = int.from_bytes(raw[pos:pos+4],'little')
    power,frac = divmod(head,1<<23)
    assert power<255
    scale = ((1<<23)+frac)<<(power-1) if power else frac
    packed = int.from_bytes(raw[pos+4:pos+4+(count+1)//2],'little')
    assert packed < 16**count
    digits = [((packed>>(4*i)) & 15)-7 for i in range(count)]
    assert max(digits)<=7 and (scale or not any(digits))
    return scale,digits


def terminal(history,raw,second):
    hits = []
    for k,(offset,n) in enumerate(((0,220),(114,192),(214,13),(225,17))):
        total = [0]*n
        for record in history:
            scale,q = integers(record,offset,n)
            total = [a-scale*b for a,b in zip(total,q,strict=True)]
        peak,a = integers(raw,offset,n)
        other,b = integers(second,offset,n)
        assert peak==other
        for i,h in enumerate(total):
            if peak==0:
                assert h==0
                continue
            j,r = divmod(h,peak)
            if 2*r==peak and -7<=j<7:
                assert a[i] in (j,j+1) and b[i] in (j,j+1)
                hits.append((k,i,f'{2*j+1}/2',a[i],b[i]))
            else:
                assert a[i]==b[i]
    return hits


def unpack(source,mode):
    raw,_ = encode(source,mode)
    stream = BytesIO(raw)
    held = []
    outputs = []
    ties = []
    for i,image in enumerate(source):
        pole = (image==[0.,0.,1.]).all()
        tag = stream.read(1)
        if mode=='Clear' and pole:
            assert tag==b'\x03'
            held.clear()
        else:
            if mode=='Independent':
                assert tag==b'\x00'
                held.clear()
            else:
                assert tag==(b'\x02' if mode=='Preview' and i==1 else b'\x01')
            payload = stream.read(238)
            if i==3:
                assert pole
                target = np.zeros((221,2))
                for previous in held:
                    target -= read_field(previous,'Split',False)
                ties = terminal(held,payload,layouts([target],False)['Split'])
            held.append(payload)
        # Sum just the saved records and this observation anew at each visit.
        xy = sum((field(BytesIO(r)) for r in held),np.zeros((221,2)))
        theta = np.hypot(xy[:,0],xy[:,1])
        factor = np.divide(-np.sin(theta),theta,out=-np.ones(221),where=theta!=0)
        outputs.append(np.column_stack((xy*factor[:,None],np.cos(theta))))
        if tag==b'\x02':
            held.pop()
    assert not stream.read()
    return len(raw),np.stack(outputs),ties


def rms(a):
    return sqrt(fsum(float(x)**2 for x in a.flat)/(a.size//3))


def verify(material,maps,records):
    def expect(*items):
        row = next(records).split()
        assert row==list(map(str,items)),(row,items)

    def check(head,values,tail=()):
        row = next(records).split()
        assert row[:len(head)]==list(map(str,head))
        assert row[len(head)+len(values):]==list(map(str,tail))
        a = list(map(float,row[len(head):len(head)+len(values)]))
        assert np.isfinite(a).all() and min(a)>=0
        np.testing.assert_allclose(a,values,atol=2e-14,rtol=0)

    valid = True
    primary = {}
    second = {}
    for mode in METHODS:
        values = {}
        for schedule,times in SAMPLES.items():
            key = material,mode,schedule
            pair = [unpack([maps[t][j] for t in times],mode) for j in (0,1)]
            expect('bytes',*key,pair[0][0],pair[1][0])
            for j,(_,_,hits) in enumerate(pair):
                expect('terminal',*key,j,len(hits),sum(h[-2]!=h[-1] for h in hits))
                for hit in hits:
                    expect('half',*key,j,*hit)
            for i,t in enumerate(times):
                current = np.stack([branch[1][i] for branch in pair])
                values[schedule,t] = current
                if i==1:
                    second[mode,schedule] = current
                error = current-maps[t]
                common = rms(error.mean(axis=0))
                delta = rms(np.diff(error,axis=0))
                endpoint = rms(error)
                assert abs(endpoint**2-common**2-delta**2/4)<2e-15
                down = sum(z<=0 for branch in current for x,y,z in branch)
                if mode!='Clear' and t==8 and down:
                    valid = False
                check(('view',*key,t),(endpoint,delta,common,rms(current[1]-current[0])),(down,))
        for t in (2,8,14):
            a,b = values['Early',t]-values['Late',t]
            drift = rms(b-a)
            check(('drift',material,mode,t),(rms(a),rms(b),drift))
            if t==8:
                primary[mode] = drift
    for name in SAMPLES:
        np.testing.assert_array_equal(second['Commit',name],second['Preview',name])
    if material=='analytic':
        ok = max(primary['Independent'],primary['Preview'])<=1e-12<primary['Commit']
        expect('primary','unresolved' if not valid else 'pass' if ok else 'fail')


def main():
    from trace import inputs
    rows = iter((HERE/'visit.txt').read_text().splitlines())
    reference = {(m,t):v for t,m,v in inputs() if t in (2,3,7,8,14)}
    assert len(reference)==15
    for label in ('analytic','table','neural'):
        verify(label,{t:reference[label,t] for t in (2,3,7,8,14)},rows)
    assert next(rows,None) is None
    print('PASS 48 streams, 96 views, 36 schedule comparisons and terminal code checks')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
