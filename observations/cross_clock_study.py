"""Recover the published timing comparison and evaluate the declared lighting schedule."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import runpy
import sys
import numpy as np
from cross_clock_core import ARMS,close
from cross_clock_report import inputs,evaluate,lines
from cross_clock_table import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLAN = '9ca638b56a904719cf1a66e4479ce1bd6bb6cb5f61d60b2b68eafe918fb79852'


def dependencies():
    sys.path[:0] = [str(ROOT/'penalties'),str(ROOT)]
    import packing
    assert Path(packing.__file__).resolve()==ROOT/'penalties/packing.py'
    assert Path(packing.audit.__file__).resolve()==ROOT/'penalties/trace.py'
    assert Path(packing.audit.study.__file__).resolve()==ROOT/'penalties/study.py'
    return packing


def recovered(packing):
    audit = packing.audit
    stream = StringIO()
    with redirect_stdout(stream):
        packing.run()
    audit.compare_lines(stream.getvalue(),(ROOT/'penalties/packing.txt').read_text(),
                        'penalties/packing.txt')
    # Capture the actual fold vector before the archived audit calls crossfit.
    read = audit.study.inputs
    observed = []
    def labels():
        design,folds,ref,fine,controls = read()
        observed.append((design.copy(),folds.copy(),ref.copy()))
        return design,folds,ref,fine,controls
    with patch.object(audit.study,'inputs',labels):
        trace = audit.record()
    fixture = audit.fixture()
    audit.check(trace,fixture)
    (_,weather) = fixture
    (_,designs,entries,images) = trace
    (design,folds,ref), = observed
    np.testing.assert_array_equal(np.bincount(folds),[45,42,39,38])
    np.testing.assert_array_equal(design,designs[0])
    gate = audit.SURFACE.smooth((audit.SURFACE.packed(ref)[...,0]/255.-.04)/.90)
    close(gate,audit.codes(ref)[0].reshape(len(ref),2),1e-12)
    states = {}
    for (arm,q,target,_),image in zip(entries,images[1:],strict=True):
        np.testing.assert_array_equal(target,ref)
        if arm in ARMS:
            assert arm not in states
            packing.channels(q,image)
            states[arm] = q
    e = inputs(weather,folds,design,ref,states)
    return e,gate,ref,states


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert sha256((HERE/'CrossFittedClockPlan.md').read_bytes()).hexdigest()==PLAN
    packing = dependencies()
    data = recovered(packing)
    shade = runpy.run_path(str(ROOT/'acquisition/study.py'))['shade']
    output = evaluate(*data,packing.audit.POND.advance,packing.audit.SURFACE.material,shade)
    rows = list(lines(output))
    validate(rows)
    print(*rows,sep='\n')


if __name__=='__main__':
    main()
