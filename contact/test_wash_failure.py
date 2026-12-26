"""Post hoc localization of the discrepancy, independent of the archive."""
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'footprint'))
import replay

n = 0
for order,hit,end in product((False,True),(False,True),(7,8,10,12,13,14,16)):
    actual,_ = replay.replay(order,hit,end,1)
    for (x,y),value in zip(replay.XY,actual,strict=True):
        old = replay.scalar(x,y,order,hit,end)
        assert old-value==(1/16 if end==7 else 0)
        n += int(old!=value)
        if end==7:
            # Independent event-time arithmetic in 1/32 mm.
            depth = 8 if y>=0 else 0
            dose = 16 if hit and 4*x*x+9*y*y<=144 else 0
            if order:
                depth = (depth//2 if x<=0 else depth)+dose
            else:
                depth += dose
                if x<=0:
                    depth //= 2
            assert value==depth/32
    if end==7 and hit:
        omitted,_ = replay.replay(order,False,end,1)
        for i,(x,y) in enumerate(replay.XY):
            contrast = replay.scalar(x,y,order,True,end)-replay.scalar(x,y,order,False,end)
            assert contrast==actual[i]-omitted[i]
assert n==884
print('All 884 discrepancies are positive 1/16 mm offsets at seven seconds.')
