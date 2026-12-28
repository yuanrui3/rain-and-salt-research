"""Verify tables, assumptions and manuscript claims from archived schedule errors."""
from pathlib import Path

root = Path(__file__).resolve().parent
first = (root/'ScheduleOracle.md').read_text()
second = (root/'ScheduleJoint.md').read_text()
paper = (root/'ShortPaper.md').read_text()
rows = [s.split() for s in (root/'schedule-oracle.txt').read_text().splitlines()]
one = {(r[0],r[1]):r[2:] for r in rows[1:25]}
joint = {(r[0],r[1]):r[2:] for r in map(str.split,(root/'schedule-oracle-joint.txt').read_text().splitlines()[1:])}
fits = rows[25][2:]
def signed(value):
    return f'{value:+.3f}'.replace('-','−')


wins = []
for arm in fits:
    fields = [signed(float(one[channel,arm][i])*1e6)
              for channel in ('rough_order','normal_order') for i in [0,1]]
    assert '| '+arm+' | '+' | '.join(fields)+' |' in first
    scores = [signed(float(joint[arm,key][2])*100)+'%' for key in ['duration','strata','pair']]
    assert '| '+arm+' | '+' | '.join(scores)+' |' in second
    for key in ['duration','strata']:
        assert joint[arm,key][3]=='0'
    if max(map(float,joint[arm,'pair'][:2])) < -1e-9:
        wins.append(arm)
    for channel in ['ice_order','order_2s']:
        assert float(one[channel,arm][2])>1e-9
assert wins==['endpoint','history','schedule','both']
assert 'Four of six fitted corrections' in second
assert '30 pairs favored the correction, 103 tied' in first
assert one['normal_order','both'][-3:]==['30','103','31']
for row in rows[26:28]:
    assert f'{float(row[1]):.8f} mm' in first
for amount in [*joint['both','pair'][:2],one['rough_order','both'][1]]:
    assert f'{-float(amount)*1e6:.3f}' in second
for key,n in [('rough_order',5),('normal_order',4)]:
    assert sum(float(one[key,a][1]) < -1e-9 for a in fits)==n
    assert all(float(one[key,a][0])>0 for a in fits)
assert 'four of six corrections' in paper
assert '1,024 policies' in paper and '0.00057362 mm' in paper
