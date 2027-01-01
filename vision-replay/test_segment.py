"""Hand-sized local envelope test using a fake reader. No route content."""
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import warnings
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from audit_segment import read,review


def check():
    def event(kind,stamp,**fields):
        return SimpleNamespace(which=lambda:kind,logMonoTime=stamp,valid=True,
                               **{kind:SimpleNamespace(**fields)})
    def rows():
        yield event('unrelated',1)
        for i in (1,2,3):
            for key,offset in (('wideRoadCameraState',20),('narrowRoadCameraState',0)):
                yield event(key,i*50+12,frameId=i+offset,timestampSof=i*50,timestampEof=i*50+10)
            yield event('modelV2',i*50+40,frameId=i,frameIdExtra=i+20,timestampEof=i*50+10,
                        laneLineProbs=(.1,.2,.3,.4),big=False)

    class Reader:
        @staticmethod
        def from_bytes(data):
            assert data==Path(__file__).read_bytes()
            return rows()
    class Broken:
        @staticmethod
        def from_bytes(data):
            warnings.warn('malformed fixture',RuntimeWarning)
            return rows()
    result=read(Path(__file__),Reader)
    assert result['inventory']['accepted']==3
    assert result['pairing']['methods']['ordinal']['same']==3
    assert not any(k in json.dumps(result) for k in ('laneLineProbs','timestampEof','frameId'))
    for func,kind in [(lambda:read(Path(__file__),Broken),RuntimeWarning),
                      (lambda:review([]),ValueError),
                      (lambda:review(e for e in rows() if e.which()!='wideRoadCameraState'),ValueError)]:
        try:
            func()
        except kind:
            continue
        raise AssertionError('accepted incomplete input')
    print('PASS injected reader, aggregate-only response, corruption warning, empty and missing-camera cases')


if __name__=='__main__':
    assert __debug__
    check()
