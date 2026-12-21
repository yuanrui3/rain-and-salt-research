"""Test report and independent path replay without external nights."""
from unittest.mock import patch
import numpy as np
from transfer_report import parse,report
from transfer_replay import verify
from transfer_score import run
from slack_report import parse as previous
from slack_score import run as prior_run


def fixture():
    rng = np.random.default_rng(2489)
    w = np.repeat(rng.normal(size=(512,19)),2,axis=0)
    nights = [((0.,0.),(.125*(1+i%4) if i//4%4==0 else 1.,1.)) for i in range(512)]
    y = rng.random((2,512,2,2))
    earlier = previous([' '.join(map(str,r)) for r in prior_run(nights,y)])
    def read(path):
        j = int(path.name=='pairs.jsonl')
        z = np.array([h[j] for p in nights for h in p])
        return w,z,y[j].reshape(1024,2),None
    with patch('transfer_score.audit.read',side_effect=read):
        lines = [' '.join(map(str,r)) for r in run(nights,y,earlier)]
    return lines,earlier,read


if __name__=='__main__':
    lines,earlier,read = fixture()
    result = parse(lines)
    verify(result,earlier,read)
    text = report(result)
    assert len([r for r in text.splitlines() if r.startswith('|')])==14
    for i,k in ((0,3),(2,5),(48,3),(60,2)):
        bad = lines.copy()
        row = bad[i].split()
        row[k] = '90000'
        bad[i] = ' '.join(row)
        try:
            parse(bad)
        except AssertionError:
            continue
        raise AssertionError('damaged row accepted')
