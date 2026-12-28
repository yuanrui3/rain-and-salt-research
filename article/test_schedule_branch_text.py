from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):
    return (base/name).read_text()
def rows(stem):
    return [l.split() for l in read('schedule-'+stem+'.txt').splitlines()[1:]]
data=rows('stability')
doc=read('ScheduleStability.md')
assert [r for r in doc.splitlines() if r.startswith('| ')][2:]==[
    '| '+' | '.join([r[0].replace(',',', '),r[1],r[3],r[7]])+' |' for r in data[:-1]]
assert data[-1]==['joint','111','0'] and '111 of 164' in doc and 'none of four' in doc
first=rows('reversal')
assert ['pair','15','138','11'] in first and ['fold','2','2','0'] in first
assert '15 wins and 11 unresolved cases' in read('ScheduleReversal.md')
case,=[r for r in first if r[0]=='pair146']
assert max(map(float,case[5:]))< -0.12e-6
wins=[r[0] for r in rows('resolve') if r[1]=='win']
assert len(wins)==5 and ', '.join(wins[:-1])+' and '+wins[-1] in read('ScheduleResolve.md')
remaining=rows('branch')
assert len(remaining)==6 and all(r[1]=='excluded' for r in remaining)
ids=[r[0] for r in remaining]
end=read('ScheduleBranch.md')
assert ', '.join(ids[:-1])+' and '+ids[-1] in end
assert f'{15+len(wins)} feasible deletions and {138+len(ids)} exclusions' in end
