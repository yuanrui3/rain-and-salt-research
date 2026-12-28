from pathlib import Path
here=Path(__file__).resolve().parent
def rows(name):
    return [r.split() for r in (here/name).read_text().splitlines()[1:]]
doc=(here/'WeatherJoinRatio.md').read_text()
data=rows('weather-join-ratio.txt')
for j,label in enumerate(['Roughness','Normal vector']):
    a,b=data[2*j:2*j+2]
    assert b[3]=='0'
    assert f'| {label} | {float(a[7]):.3f}% | {float(b[7]):.3f}% |' in doc
assert f'{float(data[3][5]):.6f} to {float(data[2][5]):.6f}' in doc
report=(here/'WeatherJoin.md').read_text()
for row in rows('weather-join.txt'):
    if row[1]=='min':
        assert f"{float(row[3]):.3e}".split('e')[0]+' × 10' in report
