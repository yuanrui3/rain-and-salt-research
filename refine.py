"""Check numerical sensitivity on identical trajectories. Use a finer replay for evaluation only."""
import json, sys
from pathlib import Path
import numpy as np
from runpy import run_path
from contextlib import redirect_stdout
import io
original, fine = sys.argv[1:]
sys.argv[1:]=[original]
with redirect_stdout(io.StringIO()):
    m=run_path(str(Path(__file__).with_name("fit.py")))
new=[json.loads(line) for line in Path(fine).read_text().splitlines()]
assert len(new)==len(m['records'])
assert all(a[:-1]==b[:-1] and a[-1][1]==b[-1][1] for a,b in zip(new,m['records']))
z=np.array([r[-1][0] for r in new])
print('MAE vs a 2 s integration on the same nights, fixed networks trained on the original 10 s labels')
print('Order of columns is arrival, parked, idle')
for s in ['test','longer']:
    ix=m['splits']==s
    print(s)
    for name, pred in {'10 s physics':m['y'],**m['preds']}.items():
        print(name,m['fmt'](abs(pred[ix]-z[ix]).mean(0)))
