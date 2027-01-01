"""Independent message construction and opt-in interface tests without a recording."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
import sys
import warnings
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_segment import arguments,read,review,validate_grid
from grid_audit import summarize
from test_grid_audit import irregular
from windows import MS,SECOND as S

GRID=(3*S-5*MS,5*MS,73)


def messages():
    # Construct the known irregular example without its transform function.
    for i,delta in enumerate((0,50,110,160,210,250,300,350)):
        t=3*S+delta*MS
        for kind,base in (('narrowRoadCameraState',10),('wideRoadCameraState',100),('modelV2',10)):
            if i==3 and base==100:
                continue
            model=kind=='modelV2'
            item=SimpleNamespace(frameId=i+base,timestampEof=t)
            if model:
                item.frameIdExtra=i+100
                item.laneLineProbs=(0.,0.,1.,1.)
                item.big=i>=6
            else:
                item.timestampSof=t-4*MS
            yield SimpleNamespace(which=lambda k=kind:k,logMonoTime=t+(25 if model else 5)*MS,
                                  valid=True,**{kind:item})


class Reader:
    calls=0

    @classmethod
    def from_bytes(cls,data):
        cls.calls+=1
        assert data==Path(__file__).read_bytes()
        return messages()


def refuse(fn,exc=ValueError):
    try:
        fn()
    except exc:
        return
    raise AssertionError('unsupported reader configuration accepted')


def check():
    path=Path(__file__)
    base=read(path,Reader)
    detail=read(path,Reader,exposures=True)
    plain=read(path,Reader,grid=GRID)
    both=read(path,Reader,grid=GRID,exposures=True)
    assert Reader.calls==4 and set(base)=={'inventory','pairing'}
    assert base['inventory']['accepted']==7 and base['inventory']['models']==8
    assert base['inventory']['reasons_nonexclusive']=={'missing_wide':1}
    expected=summarize(irregular(),*GRID)
    assert expected['coverage']['supported']==43 and expected['methods']['available']['rows']==28
    assert both=={**detail,'grid':expected} and plain=={**base,'grid':expected}
    assert {**base,'exposures':both['exposures']}==detail
    assert set(expected)=={'coverage','methods'}
    assert set(expected['coverage'])=={'scheduled','outside','invalid','break_between','supported','no_available'}
    for v in expected['methods'].values():
        assert set(v)=={'rows','future_capture','unavailable','max_wait_ns','frames'}
        assert all(type(x) is int and x>=0 for x in v.values())
    none=review(messages(),grid=(1,1,7))['grid']
    assert none['coverage']['outside']==none['coverage']['scheduled']==7
    assert all(v['rows']==0 for v in none['methods'].values())
    # No file or decoder access for invalid schedules.
    for bad in ((),(1,2),(True,2,3),(1,2.,3),(0,1,1),(1,1,-1),(1,1,1_000_001),[1,2,3]):
        refuse(lambda:read(None,Reader,grid=bad))
    assert Reader.calls==4
    validate_grid((1,1,1_000_000))
    argv=['--narrow-main-wide-extra','synthetic']
    assert arguments(argv)[1].grid is None
    assert arguments(argv+['--grid-ns',*map(str,GRID)])[1].grid==GRID
    for bad in ([],['1','2'],['1.5','2','3'],['1','2','0'],['1','2','1000001']):
        with redirect_stderr(StringIO()):
            refuse(lambda:arguments(argv+['--grid-ns',*bad]),SystemExit)
    class Broken:
        @staticmethod
        def from_bytes(data):
            yield from messages()
            warnings.warn('incomplete segment',RuntimeWarning)
    refuse(lambda:read(path,Broken,grid=GRID),RuntimeWarning)
    refuse(lambda:review(reversed(list(messages())),grid=GRID))
    print('PASS default, exposure, grid and combined, 73 ticks, empty support, bad schedules and late warning')


if __name__=='__main__':
    assert __debug__
    check()
