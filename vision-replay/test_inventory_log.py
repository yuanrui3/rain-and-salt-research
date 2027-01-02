"""O1ai. Injected one-pass reader. No log, networking or openpilot install."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch
import warnings
sys.path.insert(0, str(Path(__file__).resolve().parent))
from inventory_log import main

SEGMENT = Path(__file__)
LOCAL = ['--local', str(SEGMENT), '--narrow-main-wide-extra']
RAW = SEGMENT.read_bytes()
DIGEST = hashlib.sha256(RAW).hexdigest()


def expected(tag):
    # All counters fixed by hand. The absent middle model leaves one ID gap.
    return dict(input=tag, opportunities=None,
                inventory=dict(narrow=3, wide=3, models=2, paired_unique=2, accepted=2,
                               multiple_reasons=0, narrow_nonmonotone=0, wide_nonmonotone=0,
                               model_nonmonotone=0, model_switches=0, model_gaps=1,
                               reasons_nonexclusive={}),
                narrow=dict(referenced=dict(valid=2,invalid=0),unreferenced=dict(valid=1,invalid=0)),
                wide=dict(referenced=dict(valid=2,invalid=0),unreferenced=dict(valid=0,invalid=1)))


def messages():
    # Deliberately different stamps, IDs, extra-minus-main, order of roles and lanes.
    def event(name, stamp, valid=True, **values):
        return SimpleNamespace(which=lambda:name, logMonoTime=stamp, valid=valid,
                               **{name:SimpleNamespace(**values)})
    yield SimpleNamespace(which=lambda:'irrelevant')
    for i in (31,32,33):
        t = i*50_000_000
        yield event('wideRoadCameraState',t+8,i!=32,frameId=i+700,
                    timestampSof=t,timestampEof=t+5)
        yield event('narrowRoadCameraState',t+9,frameId=i,timestampSof=t,timestampEof=t+6)
        if i!=32:
            yield event('modelV2',t+10,frameId=i,frameIdExtra=i+700,
                        timestampEof=t+6,laneLineProbs=(0.,.25,.75,1.),big=True)


class Reader:
    def __init__(self, factory=messages):
        self.factory = factory
        self.calls = self.ends = 0

    def from_bytes(self, raw):
        self.calls += 1
        assert self.calls == 1 and raw == RAW
        payload = self.factory()
        def stream():
            yield from payload
            self.ends += 1
        return stream()


def invoke(argv, reader, reject=False):
    out,err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            main(argv,reader=reader)
        except SystemExit as exc:
            assert reject and exc.code==2 and not out.getvalue()
            assert err.getvalue() and 'test-private-message' not in err.getvalue()
            return
    assert not reject and not err.getvalue()
    return json.loads(out.getvalue())


def check():
    if not __debug__:
        raise RuntimeError('assertions required')
    unused = Reader()
    assert invoke(['--example'],unused)==expected('synthetic')
    for args in ([],LOCAL[:2],LOCAL+['--example'],['--example','--sha256',DIGEST],
                 LOCAL+['--sha256','bad'],LOCAL+['--sha256','0'*64]):
        invoke(args,unused,True)
    with patch.object(Path,'read_bytes',return_value=b''):
        invoke(LOCAL,unused,True)
    assert unused.calls==0
    local = Reader()
    assert invoke(LOCAL+['--sha256',DIGEST.upper()],local)==expected('local')
    assert (local.calls,local.ends)==(1,1)
    rows = list(messages())
    for e in rows:
        if e.which()=='modelV2':
            e.modelV2.laneLineProbs=(1.,)*4
    assert invoke(LOCAL,Reader(lambda:rows))==expected('local')
    middle, = [e for e in rows if e.which()=='wideRoadCameraState' and not e.valid]
    middle.valid=True
    corrected=expected('local')
    corrected['wide']['unreferenced']=dict(valid=1,invalid=0)
    assert invoke(LOCAL,Reader(lambda:rows))==corrected
    for kind in ('modelV2','narrowRoadCameraState','wideRoadCameraState'):
        retained = [x for x in messages() if x.which()!=kind]
        report = invoke(LOCAL,Reader(lambda:retained))
        inv = report['inventory']
        assert inv['accepted']==0 and report['opportunities'] is None
        if kind=='modelV2':
            assert inv['models']==0 and inv['reasons_nonexclusive']=={}
            assert report['wide']['unreferenced']==dict(valid=2,invalid=1)
        else:
            role = 'narrow' if kind.startswith('narrow') else 'wide'
            assert inv[role]==0 and inv['models']==2
            assert inv['reasons_nonexclusive']=={'missing_'+role:2}

    def early():
        warnings.warn('test-private-message', RuntimeWarning)
        return messages()
    def late():
        yield from messages()
        warnings.warn('test-private-message', RuntimeWarning)
    def broken():
        yield from messages()
        print('test-private-message')
        raise RuntimeError('test-private-message')
    def noisy():
        print('test-private-message')
        return messages()
    assert invoke(LOCAL,Reader(noisy))==expected('local')
    for factory in (early,late,broken,lambda:(),lambda:rows[:1],lambda:reversed(rows)):
        bad = Reader(factory)
        invoke(LOCAL,bad,True)
        assert bad.calls==1
    print('PASS example, byte identity, one pass, count-only output, missing streams, corruption')


if __name__ == '__main__':
    check()
