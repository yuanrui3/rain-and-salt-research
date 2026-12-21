"""Check the prose, tables, invented metadata and displayed marks together."""
from pathlib import Path
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from audit import audit, fixture, scenarios, DEMO
from resolution import power, tail

HERE = Path(__file__).resolve().parent


def validate(report, design, resolution, chart):
    rows = [s.split() for s in (HERE/'counts.txt').read_text().splitlines()[1:]]
    table = [s for s in report.split('## Applying the check')[0].splitlines() if s.startswith('| ')][1:]
    for (name, triples, fixed, parents), nums, line in zip(scenarios(),rows,table,strict=True):
        value = audit(fixture(triples,fixed,parents),DEMO)
        assert nums[:3] == [name,str(len(triples)),str(len(triples)*8)]
        assert list(map(int,nums[4:6])) == [value.forced_train,value.forced_test]
        assert nums[3] == ','.join(map(str,value.components))
        assert nums[6] == (','.join(map(str,value.possible_test_counts)) or 'none')
        fields = [s.strip() for s in line.strip('|').split('|')]
        assert fields[1:] == [*nums[1:3],nums[3].replace(',',', '),
                              nums[6].replace(',',' or ') if nums[6]!='none' else 'None']
    assert 'all 255 nonempty subsets' in report and '1,012 cases' in report
    assert '4,096 binary assignments' in report
    assert '64 examples' in report and '48 combinations' in report
    dots = ET.fromstring(chart).findall('{http://www.w3.org/2000/svg}circle')
    plotted = [(int(c.attrib['cx']),int(c.attrib['cy'])) for c in dots]
    expected = [(70+343*j+64*k+14*p,204+44*i)
                for j,(_,triples,_,_) in enumerate(list(scenarios())[:3]) for i,k,p in triples]
    assert sorted(plotted) == sorted(expected)
    assert 'one capture linking the blocks' in design
    for n in (1,2,6,8,9):
        row = f'| {n} | {tail(n,n)} | {tail(n,n-1)} | {float(power(n,F(4,5))):.6f} |'
        assert row in resolution
    assert next(n for n in range(1,17) if tail(n,n)<=F(1,20)) == 6
    assert next(n for n in range(2,17) if tail(n,n-1)<=F(1,20)) == 9
    assert 'six resolved groups' in resolution and 'first opportunity is nine' in resolution


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    args = [(HERE/f).read_text() for f in ('Results.md','Plan.md','Resolution.md','design.svg')]
    validate(*args)
    for i, token in ((0,'8, 8'),(0,'1 or 4'),(0,'1,012'),(0,'48 combinations'),
                     (1,'one capture'),(2,'0.167775'),(2,'first opportunity is nine'),
                     (3,'cx="70"')):
        edited = args.copy()
        edited[i] = edited[i].replace(token, 'cx="71"' if i == 3 else '1')
        try:
            validate(*edited)
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS six split rows, 97 diagram marks, five sign rows and eight altered claims')
