"""Cross-check the example, the fixed alternatives and the duration counts."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def lines(name):
    return (HERE/name).read_text().split('```')[1].strip().splitlines()


def claims():
    joint = lines('SweepJoint.md')
    for precision in ('continuous','byte'):
        row, = [s.split() for s in joint if s.startswith(f'neural {precision} 1.0 ')]
        first,second,third = (float(v)*1e6 for v in row[6:9])
        if precision=='continuous':
            yield f'from {first:.3f} to {second:.3f} millionths'
        else:
            assert first==second==third
            yield f'stayed at {first:.3f} millionths'
    table = lines('SweepTransfer.md')
    counts = {}
    for i in range(0,len(table),14):
        material,precision,weight = table[i].split()
        rows = [s.split() for s in table[i+1:i+13]]
        assert [int(r[0]) for r in rows]==[k for k in range(2,15) if k!=8]
        assert all(abs(float(a)-float(b))>1e-16 and abs(float(a)-float(c))>1e-16
                   for _,a,b,c in rows)
        joint_losses = sum(float(a)>max(float(b),float(c)) for _,a,b,c in rows)
        wins = [sum(float(r[1])<float(r[j]) for r in rows) for j in (2,3)]
        counts[material,precision] = (joint_losses,*wins)
    assert len(counts)==4
    assert all(counts['reference',p]==counts['neural',p] for p in ('byte','continuous'))
    yield f"both fixed alternatives on {counts['neural','byte'][0]} of 12 pairs"
    _,a,b = counts['neural','continuous']
    yield f'beat the variance-only rule on {a} pairs and the equal-component rule on all {b}'
    yield 'These durations come from one synthetic family.'


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    guide = (HERE.parent/'article/Evidence.md').read_text()
    for text in claims():
        assert guide.count(text)==1,text
    print('PASS signed error examples and duration comparisons')
