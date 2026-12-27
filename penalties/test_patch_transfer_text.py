"""Check the calibration transfer summary against the archived records."""
from pathlib import Path
folder = Path(__file__).resolve().parent
summary = (folder/'PatchTransfer.md').read_text()
paper = (folder.parent/'article/SkipRecords.md').read_text()
rows = [line.split() for line in (folder/'patch-transfer.txt').read_text().splitlines()]

for key,heading in [('clean','Clean, one centre'),('shared','Patch-wide bias, two centres'),
                    ('local','Per-centre bias, four centres')]:
    records = [r for r in rows if r[0]==key]
    groups = [r for r in records if len(r)==9]
    designs = [r for r in records if len(r)==4]
    assert len(groups)==4 and all(r[3:5]==['0','0'] for r in groups)
    joint, = [r for r in records if r[1]=='both']
    assert sum(r[2]=='4' for r in designs)==int(joint[-1])
    assert '| '+' | '.join([heading,str(len(designs)),*joint[2:]])+' |' in summary
    if key!='clean':
        assert all(r[2]=='0' and int(r[3])>0 for r in designs)
    if key=='shared':
        assert designs[0][1]=='2,14'
        for p in ('142','251'):
            counts = [r[5] for r in groups if r[1]==p]
            assert ' and '.join(counts) in summary
        assert f'All {len(designs)} two-centre designs' in paper
assert 'correct target lookup table' in summary
assert 'known phase' in paper and 'all 16 centres' in paper
