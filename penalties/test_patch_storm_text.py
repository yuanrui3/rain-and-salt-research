"""Check the endpoint and matched-pair claims against archived rows."""
from pathlib import Path
here = Path(__file__).resolve().parent
report = (here/'PatchStorm.md').read_text()
paper = (here.parent/'article/SkipRecords.md').read_text()
header,*rows = (here/'patch-storm.txt').read_text().splitlines()
assert header=='zero partial full 143 74 111 different 98'
records = {tuple(v[:4]):list(map(int,v[4:])) for v in map(str.split,rows)}
assert len(records)==len(rows)==24
for m,amb in [('neural',309),('reference',295)]:
    for key,title in [('clean','No error'),('shared','Shared offset'),('local','Per-centre offsets')]:
        a = records[m,'original',key,'full']
        b = records[m,'unit',key,'full']
        assert b==[0]*6+[164,0,0,0]
        assert a[1::2][:3]==[217,217,0] and a[-1]==13
        assert sum(a[6:9])==164 and sum(a[:6:2])==a[7]+2*a[8]
        assert f'| {title} | {a[0]} | {a[2]} | {a[4]} | {a[6]} / {a[7]} / {a[8]} | {a[9]} |' in report
    assert sum(records[m,'unit','shared','sparse'][:6:2])==amb and str(amb) in report
assert '13 of those 98 pairs' in report and '13 of the 98' in paper
