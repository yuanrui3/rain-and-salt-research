"""Optional reproduction with the six unmodified Spadaccia et al. (2023) files."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

from geometry import solve
from check import check

HERE = Path(__file__).resolve().parent
LEVELS = (F(0),F(1,2),F(1),F(2))
BANDS = ((0,1),(0,2),(1,2),(0,1,2))


def read(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError('unexpected file digest')
    lines = data.decode('latin1').splitlines()
    header = ['#time[s]','#temperatures[°C]','#stdv_temperatures[°C]']
    for channel in ('blue','green','red'):
        header.extend('#'+x+channel for x in ('Q','stdvQ','R','stdvR'))
    assert lines[0].split() == header
    rows = []
    prev = None
    for line in lines[1:]:
        fields = line.split()
        assert len(fields)==15
        t = F(fields[0])
        assert prev is None or t>prev
        prev = t
        record = [(F(fields[i]),F(fields[i+1])) for i in (5,9,13)]
        assert all(s>=0 for _,s in record)
        rows.append(record)
    assert len(rows)=={'CR':52,'mars_cold':63,'mars_hot':58}[path.stem.rsplit('_',1)[0]]
    return rows


def classify(rows):
    last = [False]*4
    for k in LEVELS:
        flags = []
        for indices in BANDS:
            boxes = [[(record[i][0]-k*record[i][1],record[i][0]+k*record[i][1])
                      for i in indices] for record in rows]
            witness = solve(boxes)
            flags.append(check(boxes,*witness))
        assert all(not a or b for a,b in zip(last,flags))
        assert not flags[-1] or all(flags[:3])
        yield k, flags
        last = flags


def run(source):
    files = (HERE/'inputs.txt').read_text(encoding='ascii').splitlines()
    expected = {f'{name}_{angle}.txt' for name in ('CR','mars_cold','mars_hot') for angle in (5,16)}
    assert len(files)==6 and {line.split()[1] for line in files}==expected
    print('file visits SD 450+550 450+750 550+750 joint')
    for row in files:
        digest, name = row.split()
        rows = read(source/name,digest)
        for k, flags in classify(rows):
            print(name,len(rows),k,*(int(x) for x in flags),flush=True)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions and the directory of six text files')
    run(Path(sys.argv[1]))
