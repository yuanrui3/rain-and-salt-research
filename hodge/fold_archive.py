"""Indexed storage for complete pairs. The table gives absolute starts."""
from itertools import accumulate,product
from pathlib import Path
import zlib
import numpy as np
import fold
import fold_check
import normal_pair as pair
from seek import compress,inflate,choose

HERE = Path(__file__).resolve().parent
TIMES = (2,3,7,8,10,12,13,14,16)
MATERIALS = ('analytic','table','neural')
HEADER = 'time material spatial grid mode independent three four deflate tag3 tag4'


def indexed(records):
    if not records or any(not 0<len(x)<=476 for x in records):
        raise ValueError('record width')
    offsets = list(accumulate(map(len,records),initial=4*len(records)))
    if offsets[-1]>=2**32:
        raise ValueError('archive length')
    return b''.join(i.to_bytes(4,'little') for i in offsets[:-1])+b''.join(records)


def record(file,n,j):
    if not 0<=j<n or len(file)<4*n:
        raise ValueError('index')
    def entry(i):
        return int.from_bytes(file[4*i:4*i+4],'little') if i<n else len(file)
    left,right = entry(j),entry(j+1)
    if entry(0)!=4*n or not 4*n<=left<right<=len(file) or right-left>476:
        raise ValueError('boundary')
    return file[left:right]


def inputs(records,original):
    scores = {}
    for line in original[1:]:
        row = line.split()
        k = tuple(row[:5])
        assert k not in scores and row[5:8]==['476','ok','0']
        scores[k] = list(map(float,row[8:]))
    output = {}
    for time,material,source in records:
        for spatial,grid,mode in product(pair.CODECS,('out','in'),pair.MODES):
            key = str(time),material,spatial,grid,mode
            assert key not in output
            payload = pair.encode(source,mode,spatial,grid=='in')
            decoded = pair.decode(payload,mode,spatial,grid=='in')
            e,d,c,down = pair.metrics(source,decoded)
            assert down==0
            actual = [e,d,c,*pair.response_terms(source,decoded)]
            np.testing.assert_allclose(actual,scores.pop(key),atol=1e-12,rtol=0)
            output[key] = payload
    assert not scores and len(output)==810
    return output


def candidates(original):
    yield f'zlib {zlib.ZLIB_VERSION} {zlib.ZLIB_RUNTIME_VERSION}'
    for k,v in original.items():
        yield ' '.join((*k,compress(v).hex()))


def check(original,lines):
    source = iter(lines)
    tag,built,runtime = next(source).split()
    assert tag=='zlib'
    different = 0
    series = {}
    for k,raw in original.items():
        *key,hexdata = next(source).split()
        assert tuple(key)==k
        zipped = bytes.fromhex(hexdata)
        assert zipped.hex()==hexdata and inflate(zipped,476)==raw
        different += int(compress(raw)!=zipped)
        t,*family = key
        series.setdefault(tuple(family),{})[int(t)] = raw,zipped
    assert next(source,None) is None
    if (built,runtime)==(zlib.ZLIB_VERSION,zlib.ZLIB_RUNTIME_VERSION) and different:
        raise ValueError('same-version compression changed')
    out = [HEADER]
    for family,group in sorted(series.items()):
        material,codec,grid,mode = family
        assert set(group)==set(TIMES)
        packed = []
        for t in TIMES:
            raw,zipped = group[t]
            formats = []
            for m in (1,3,4):
                blob = fold.encode(raw,codec,m)
                fold_check.verify(raw,codec,m,blob)
                formats.append(blob)
            formats.append(choose(raw,zipped))
            packed.append(formats)
        for m,col in zip((1,3,4,0),zip(*packed,strict=True),strict=True):
            file = indexed(col)
            assert len(file)==sum(len(x)+4 for x in col)
            for j in reversed(range(len(TIMES))):
                x = record(file,len(TIMES),j)
                assert x==col[j]
                recovered = fold.decode(x,codec,m) if m else x if len(x)==476 else inflate(x,476)
                assert recovered==group[TIMES[j]][0]
        for t,row in zip(TIMES,packed,strict=True):
            tags = ['raw' if len(x)==476 else ''.join(str((x[0]>>(2*i))&3) for i in range(4))
                    for x in row[1:3]]
            out.append(' '.join(map(str,[t,*family,*[len(x)+4 for x in row],*tags])))
    return out,different


if __name__=='__main__':
    import sys
    if not __debug__ or sys.argv[1:] not in (['compress'],['verify']):
        raise SystemExit('Enable assertions and specify compress or verify')
    from trace import inputs as replay
    raw = inputs(replay(),(HERE/'pair_scores.txt').read_text().splitlines())
    if sys.argv[1]=='compress':
        print(*candidates(raw),sep='\n')
    else:
        report,changed = check(raw,(HERE/'fold_candidates.txt').read_text().splitlines())
        print('Locally different compressed streams:',changed,file=sys.stderr)
        print(*report,sep='\n')
