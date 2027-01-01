"""A brute-force oracle on manufactured clocks. No segment or native reader needed."""
from dataclasses import replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace
import json
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from align import Camera,Prediction
from exposure_audit import inspect
from audit_segment import read

LANES=(.1,.2,.3,.4)
OK='matched/by/ended'


def small(t=100):
    return ([Camera(1,60,70,80),Camera(2,95,100,101)],
            [Camera(11,60,70,80),Camera(12,100,105,106)],
            [Prediction(0,10,20,30,LANES,False),Prediction(1,11,70,t,LANES,False)])


def oracle(inputs):
    # These cases have exactly one eligible prediction at ordinal one.
    a,b,models=inputs
    m=models[1]
    t=m.logged
    def choice(rows,goal,field):
        return min(rows,key=lambda c:(abs(field(c)-goal),field(c)))
    def label(c,wanted):
        if c is None:
            return 'missing'
        tag='other' if c.frame!=wanted else 'matched'
        stamp='later' if c.logged>t else 'by'
        bad=c.sof<1 or c.eof<c.sof or c.logged<c.eof
        phase=('unstarted','open','ended')[int(t>=c.sof)+int(t>=c.eof)]
        if bad or not c.valid:
            phase={(True,True):'bad_clock',(True,False):'invalid_clock',
                   (False,False):'invalid'}[bad,c.valid]
        return f'{tag}/{stamp}/{phase}'
    main,=[c for c in a if c.eof==m.eof]
    reference=(a[0],b[0])
    options={'reference':reference,
             'ordinal':tuple(s[1] if len(s)>1 else None for s in (a,b)),
             'nearest_message':tuple(choice(s,t,lambda c:c.logged) for s in (a,b)),
             'as_of_message':tuple(max((c for c in s if c.logged<=t),key=lambda c:c.logged)
                                   for s in (a,b)),
             'exposure_clock':(main,choice(b,main.sof,lambda c:c.sof))}
    expected={name:[dict(narrow=label(x,1),wide=label(y,11),count=1)]
              for name,(x,y) in options.items()}
    baseline,out=inspect(*inputs)
    assert out==expected and baseline['eligible']==1
    return baseline,out


def tiny():
    for t,shift,valid in product(range(80,112),(-3,0,3),(False,True)):
        a,b,m=small(t)
        b[1]=replace(b[1],sof=100+shift,valid=valid)
        oracle((a,b,m))
    a,b,m=small()
    _,h=oracle((a,b,m))
    assert h['nearest_message']==[dict(narrow='other/later/ended',wide='other/later/open',count=1)]
    b[1]=replace(b[1],eof=100)
    assert oracle((a,b,m))[1]['ordinal'][0]['wide']=='other/later/ended'
    a[0]=replace(a[0],logged=96)
    a[1]=Camera(2,90,95,104)
    b[1]=Camera(12,90,95,100,False)
    _,h=oracle((a,b,m))
    assert h['nearest_message']==[dict(narrow=OK,wide='other/by/invalid',count=1)]
    assert h['as_of_message']==h['nearest_message']
    b[1]=replace(b[1],valid=True)
    assert oracle((a,b,m))[1]['as_of_message'][0]['wide']=='other/by/ended'
    for valid in (True,False):
        a[1]=Camera(2,98,95,104,valid)
        oracle((a,b,m))
    a,b,m=small()
    base,h=oracle((a[:1],b,m))
    assert base['methods']['ordinal']==dict(missing=1,later=0,same=0,different=0)
    assert h['ordinal']==[dict(narrow='missing',wide='other/later/open',count=1)]
    oracle((a,b[:1],m))
    oracle((a[:1],b[:1],m))
    # Main starts at 60. Wide starts at 55 and 65 tie, then 64 is closer.
    skew=[Camera(11,55,59,70),Camera(12,65,69,80)]
    assert oracle((a,skew,m))[1]['exposure_clock'][0]['wide']==OK
    skew[1]=replace(skew[1],sof=64)
    assert oracle((a,skew,m))[1]['exposure_clock'][0]['wide']=='other/by/ended'
    # Two different classes in a single histogram, with a skipped first row.
    mixed=m+[Prediction(2,12,100,110,LANES,False)]
    assert inspect(a,b,mixed)[1]['ordinal']==[
        dict(narrow='missing',wide='missing',count=1),
        dict(narrow='other/later/ended',wide='other/later/open',count=1)]
    for bad in (replace(a[1],sof=59),replace(a[1],frame=1),replace(a[1],logged=80)):
        try:
            inspect([a[0],bad],b,m)
        except ValueError:
            continue
        raise AssertionError('accepted an ordering or key violation')
    try:
        inspect(a[::-1],b,m)
    except ValueError:
        pass
    else:
        raise AssertionError('accepted reversed input')


def delays():
    # Exact expected totals for a manufactured, one-row-shifted segment.
    unit=1_000_000
    def end(i):
        return (1000+50*i)*unit
    a=[Camera(i,end(i)-4*unit,end(i),end(i)+5*unit) for i in range(1,1201)]
    b=[replace(c,frame=c.frame+5000) for c in a]
    reports=[]
    for delay,phase in ((45,'unstarted'),(46,'open'),(48,'open'),(50,'ended'),(52,'ended')):
        models=[Prediction(i,i+5000,end(i),end(i)+delay*unit,LANES,False) for i in range(1200)]
        base,hist=inspect(a,b,models)
        reports.append(base)
        assert base['eligible']==1199
        for name,rows in hist.items():
            side='other/later/'+phase if name in ('ordinal','nearest_message') else OK
            assert rows==[dict(narrow=side,wide=side,count=1199)]
    assert reports.count(reports[0])==5


def wrapper():
    class Reader:
        value=LANES
        calls=0
        @classmethod
        def from_bytes(cls,data):
            cls.calls+=1
            assert data==Path(__file__).read_bytes()
            for kind,seq in zip(('narrowRoadCameraState','wideRoadCameraState','modelV2'),small()):
                for x in seq:
                    extra=(dict(frameIdExtra=x.extra,big=False,laneLineProbs=cls.value)
                           if kind=='modelV2' else dict(timestampSof=x.sof))
                    item=SimpleNamespace(frameId=x.frame,timestampEof=x.eof,**extra)
                    yield SimpleNamespace(which=lambda k=kind:k,valid=x.valid,
                                          logMonoTime=x.logged,**{kind:item})
    default=read(Path(__file__),Reader)
    extra=read(Path(__file__),Reader,exposures=True)
    Reader.value=(0,1,1,0)
    assert read(Path(__file__),Reader,exposures=True)==extra and Reader.calls==3
    assert set(default)=={'inventory','pairing'}
    assert extra.pop('exposures')==oracle(small())[1] and default==extra
    assert not any(k in json.dumps(extra) for k in ('logMonoTime','frameId','laneLineProbs','timestamp'))
    Reader.value=(0,1,1,2)
    try:
        read(Path(__file__),Reader,exposures=True)
    except ValueError:
        return
    raise AssertionError('accepted malformed lanes with no eligible predictions')


if __name__=='__main__':
    assert __debug__
    tiny()
    delays()
    wrapper()
    print('PASS 192 tiny combinations, boundary controls, five delay reports and injected reader')
