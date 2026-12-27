"""Two independently reconstructed action losses. Never load data on import."""
from pathlib import Path
import numpy as np
from fractions import Fraction as Q
import aligned_response as aligned
from check_alignment import verify
from defrost_light import evaluate,compare,close,LABELS,EPS

HERE = Path(__file__).resolve().parent
ROWS = 512*64*4


def controls(text):
    verify(text)
    result = {}
    for line in text.splitlines()[1:]:
        f = line.split()
        if f[0]=='all':
            break
        if f[2]!='mean':
            x,y,t = map(int,f[:3])
            result[(x,y),t] = tuple(map(float,f[5:7])),tuple(map(int,f[9:]))
    assert len(result)==128
    return result


def measure(keys,frost,target,reference):
    assert frost.shape==(512,2,2)
    def arms(a,second):
        assert a.shape==(2048,64,3)
        if second:
            return aligned.independent_layout(a,512,64).reshape(512,64,2,2,3)
        return a.reshape(512,2,2,64,3).transpose(0,3,1,2,4)
    close(target,reference)
    t = arms(target,False)
    ref = arms(reference,True)
    close(t,ref)
    for origin,bank in zip(aligned.GRID,aligned.maps(keys),strict=True):
        scores,repairs = [],[]
        for i,(a,b) in enumerate(bank):
            first,_,disk,clip = aligned.project(aligned.from_keys(a,frost))
            second,count = aligned.alternative(b,frost)
            close(first,second)
            assert count==(disk,clip)
            repairs.extend(count)
            if i==2:
                continue
            row = evaluate(arms(first,False),t)
            other = evaluate(arms(second,True),ref,True)
            compare(row,other)
            scores.append((row,other))
        yield origin,scores,tuple(repairs)


def aggregate(records,archive):
    data = {}
    required = {(origin,t) for origin in aligned.GRID for t in aligned.TILES}
    assert set(archive)==required
    for key,methods,repairs in records:
        assert key in required and key not in data and len(methods)==2
        expected,prior = archive[key]
        assert repairs==prior
        for pair in methods:
            compare(*pair)
            for row in pair:
                assert all(v.shape==(2,9) and np.isfinite(v).all() and v.min()>=0 for v in row[:2])
                assert row[2].shape==(2,)
                for c in row[3:]:
                    assert c.shape==(9,) and c.dtype.kind in 'iu' and c.min()>=0 and c.max()<=ROWS
        branch_deltas = []
        for j in range(2):
            full,small = [pair[j] for pair in methods]
            close(small[2]-full[2],expected)
            branch_deltas.append(np.stack(small[:2])-np.stack(full[:2]))
            for i in (4,6):
                np.testing.assert_array_equal(full[i],small[i])
        one,two = branch_deltas
        close(one,two)
        assert np.array_equal(one>EPS,two>EPS) and np.array_equal(one< -EPS,two< -EPS)
        data[key] = methods
    assert set(data)==required
    def pooled(origin,path):
        rows = [data[origin,t] for t in aligned.TILES]
        return np.mean([[m[path][:2] for m in row] for row in rows],axis=(0,3))
    for o in aligned.GRID:
        a,b = pooled(o,0),pooled(o,1)
        assert a.shape==(2,2,9)
        close(a,b)
        delta = a[1]-a[0]
        alt = b[1]-b[0]
        close(delta,alt)
        for bound in (-EPS,EPS):
            assert np.array_equal(delta>bound,alt>bound) and np.array_equal(delta<bound,alt<bound)
        counts = []
        for p,q in ((3,4),(5,6)):
            for k,i in [(0,p),(1,p),(0,q)]:
                counts.append(sum(data[o,t][k][0][i] for t in aligned.TILES))
        yield o,a,np.array(counts)


def lines(summary):
    yield 'x y lamp full compact signed_full signed_compact neg_full neg_compact neg_ref near_full near_compact near_ref'
    for (x,y),a,counts in summary:
        for j,l in enumerate(LABELS):
            values = [format(v,'.17e') for v in a[:,:,j].T.ravel()]
            for k in range(2):
                delta = Q(values[2*k+1])-Q(values[2*k])
                gap = a[1,k,j]-a[0,k,j]
                eps = Q(1,10**12)
                assert (delta>eps,delta< -eps)==(gap>EPS,gap< -EPS)
            yield ' '.join([str(x),str(y),l]+values
                           +[str(int(n)) for n in counts[:,j]])


def collect():
    import replay
    assert tuple(replay.PHASES)==aligned.TILES
    f = replay.contrast.inputs()[2]
    aligned.verify_inputs(f,replay.contrast.interaction)
    with (HERE.parent/'finer.jsonl').open() as rows:
        aligned.match_arms(rows,f)
    def stream():
        for t in aligned.TILES:
            keys = replay.reference(t)[::2][...,[0,1,3]]
            close(aligned.take(keys),replay.second_target(np.arange(16)/15,t)[...,[0,1,3]])
            target = replay.target(f,t)[...,:3]
            reference = replay.second_target(f,t)[...,:3]
            for origin,methods,repairs in measure(keys,f,target,reference):
                yield (origin,t),methods,repairs
    return aggregate(stream(),controls((HERE/'aligned.txt').read_text()))


if __name__=='__main__':
    print('\n'.join(lines(collect())))
