"""Check published statements only. No private pilot data are read."""
from pathlib import Path
from window_replay import PERIODS

root = Path(__file__).resolve().parent
report = (root/'WindowResults.md').read_text()
paper = (root.parent/'PAPER.md').read_text()
pilot = (root/'PilotResults.md').read_text()
sampling = (root/'SamplingResults.md').read_text()
rows = [[v.strip() for v in s.strip('|').split('|')]
        for s in report.splitlines() if s.startswith('| ')][1:]
assert len(rows) == 4 and sum(PERIODS) == 144 and 9 in PERIODS
assert {(r[0],r[1]) for r in rows} == {(cmd,str(cap)) for cmd in ('Hit','Miss') for cap in (2,8)}
for cmd,cap,n,*stats in rows:
    assert int(n) == sum(PERIODS)
    assert stats == (['554','1499','843','103','1507'] if cmd == 'Hit' else ['—','—','0','0','—'])
assert 'tick 554 and the last at 1499' in pilot
assert '843 loaded intervals with 103 one-tick interruptions' in pilot
assert 'First sustained clearance | 1507' in pilot
assert 'Neither miss loaded the tile' in pilot
assert '| 9 | 0 |' in sampling
assert 'no starting phase showed an unloaded sample between two loaded samples despite 103 interruptions' in paper
assert '144 partitions per run, including all nine phases at 9 ms' in paper
assert 'The encoder read every tick.' in paper
assert 'cannot regenerate this replay' in report
print('Published contact summaries agree. The archived runs remain private.')
