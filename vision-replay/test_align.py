"""Invented records only. Run with python3 -IB test_align.py."""
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from align import Camera, Prediction, audit, extract


def check():
    a=Camera(10,100000000,120000000,122000000)
    b=Camera(35,110000000,124000000,126000000)
    m=Prediction(10,35,120000000,160000000,(.1,.5,.8,.2),False)
    def one(x=a,y=b,z=m):
        return audit([x],[y],[z])
    assert one()['accepted']==1
    for changes,reason in [
        (dict(y=replace(b,sof=b.sof+1)),'skew'),
        (dict(y=replace(b,logged=m.logged+1)),'later_wide'),
        (dict(z=replace(m,extra=10)),'missing_wide'),
        (dict(x=replace(a,valid=False)),'invalid_narrow'),
        (dict(z=replace(m,valid=False)),'invalid_model'),
        (dict(z=replace(m,eof=m.eof+1)),'eof_mismatch'),
        (dict(z=replace(m,lanes=(0,1,0,float('nan')))),'lane_format')]:
        out=one(**changes)
        assert not out['accepted'] and out['reasons_nonexclusive']=={reason:1},out
    assert audit([a,a],[b],[m])['reasons_nonexclusive']=={'ambiguous_narrow':1}
    assert audit([a],[b],[m,m])['reasons_nonexclusive']=={'duplicate_model_key':2}
    def stream(x,y,z):
        def event(name, value, **kwargs):
            return SimpleNamespace(which=lambda:name, valid=value.valid,
                logMonoTime=value.logged,**{name:SimpleNamespace(**kwargs)})
        for name,row in [('wideRoadCameraState',y),('narrowRoadCameraState',x)]:
            yield event(name,row,frameId=row.frame,timestampSof=row.sof,timestampEof=row.eof)
        yield event('modelV2',z,frameId=z.frame,frameIdExtra=z.extra,
                    timestampEof=z.eof,laneLineProbs=z.lanes,big=z.big)
    assert extract(stream(a,b,m))==([a],[b],[m])
    # Only earlier records enter a decision. Duplicate audit is retrospective QA.
    for later in (replace(m,frame=11,extra=36,logged=m.logged+1),
                  replace(m,lanes=(1,1,1,1),logged=m.logged+1)):
        seq=list(stream(a,b,m))+[list(stream(a,b,later))[-1]]
        assert audit(*extract(e for e in seq if e.logMonoTime<=m.logged))==one()
    print('PASS manufactured association, time boundary, validity, collisions and prefix controls')


if __name__=='__main__':
    assert __debug__
    check()
