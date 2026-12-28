"""Verify rejection of corrupted in-memory reports without editing the archive."""
from pathlib import Path
from unittest.mock import patch
from coupled_audit import HERE,ROOT,check,np

assert __debug__
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
path=HERE/'results.txt'
report=path.read_text()
read=Path.read_text
for old,new in [('0.0007343','0.0007344'),('+0.0001536','-0.0001536'),
                ('+0.0100689','+0.0100688'),('[-0.0096726','[+0.0096726')]:
    assert report.count(old)==1,old
    def changed(p,*args,**kwargs):
        return report.replace(old,new) if p==path else read(p,*args,**kwargs)
    with patch.object(Path,'read_text',changed):
        try:
            check(data)
        except AssertionError:
            continue
        raise AssertionError('Accepted changed value '+old)
assert path.read_text()==report
