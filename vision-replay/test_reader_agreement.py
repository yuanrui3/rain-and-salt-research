"""Invented messages only. No claim that a native decoder ran."""
from pathlib import Path
from types import SimpleNamespace
import sys
import warnings
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reader_agreement import compare
from audit_segment import review


def build():
    for i in (1,2,3):
        tick=i*50
        for name in ('narrowRoadCameraState','wideRoadCameraState','modelV2'):
            model=name=='modelV2'
            body=SimpleNamespace(frameId=i+10*(name=='wideRoadCameraState'),timestampEof=tick+10)
            if model:
                body.frameIdExtra=i+10
                body.big=False
                body.laneLineProbs=(0.,.2,.7,1.)
            else:
                body.timestampSof=tick
            yield SimpleNamespace(which=lambda n=name:n,valid=True,
                                  logMonoTime=tick+(25 if model else 11),**{name:body})


def check():
    data=b'invented'
    def original(raw):
        assert raw is data
        return build()
    def run(other):
        def second(raw):
            assert raw is data
            return iter(other)
        return compare(data,original,second)
    exact=run(build())
    assert exact['per_stream_equal'] and exact['interleaved_equal']
    rows=list(build())
    rows[0].narrowRoadCameraState.timestampSof+=1
    assert review(build(),exposures=True)==review(rows,exposures=True)
    diff=run(rows)
    assert not diff['interleaved_equal'] and not diff['per_stream_equal']
    assert diff['model']['equal'] and diff['wide']['equal'] and not diff['narrow']['equal']
    rows=list(build())
    rows[0],rows[1]=rows[1],rows[0]
    assert review(build(),exposures=True)==review(rows,exposures=True)
    order=run(rows)
    assert order['per_stream_equal'] and not order['interleaved_equal']
    assert not run(rows[:-1])['model']['equal']
    for name,value in [('big',True),('frameIdExtra',42),('laneLineProbs',(0,0,0)),
                       ('laneLineProbs',(0,0,0,float('nan')))]:
        rows=list(build())
        setattr(rows[2].modelV2,name,value)
        assert not run(rows)['model']['equal']
    rows=list(build())
    rows[2].modelV2.laneLineProbs=(1,1,0,0)
    assert run(rows)==exact
    def late(raw):
        yield from original(raw)
        warnings.warn('partial input',RuntimeWarning)
    def early(raw):
        warnings.warn('decode failed',RuntimeWarning)
        return original(raw)
    for fn,exception in ((lambda:compare(data,original,late),RuntimeWarning),
                         (lambda:compare(data,early,original),RuntimeWarning),
                         (lambda:compare(b'',original,original),ValueError),
                         (lambda:run([]),ValueError),
                         (lambda:run(list(build())[::3]),ValueError),
                         (lambda:missing_field(data,original),AttributeError)):
        try:
            fn()
        except exception:
            continue
        raise AssertionError('missing rejection')
    print('PASS aggregate agreement with clock mismatch and tie reorder, field controls and late warning')


def missing_field(data,original):
    rows=list(build())
    del rows[-1].modelV2.big
    return compare(data,original,lambda raw:rows)


if __name__=='__main__':
    assert __debug__
    check()
