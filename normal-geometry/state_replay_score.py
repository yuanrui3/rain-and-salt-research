"""Frozen shared-input replay, with coverage derived from the reference."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import combinations
import numpy as np
from state_replay import pack,unpack,support,quantize
from storage_score import measure,decision,TOL


def collisions(values):
    unique = sorted(set(map(int,values)))
    same = different = 0
    members = set()
    for a,b in combinations(unique,2):
        x,y = support(a),support(b)
        if quantize(x,1)==quantize(y,1):
            members.update((a,b))
            if x==y:
                same += 1
            else:
                different += 1
    return len(unique),len(members),same,different


def records(f,g,j,fmt):
    assert f.shape==g.shape==j.shape
    decoded = np.empty((*f.shape,2))
    words = []
    limit = 65535 if fmt=='J16' else 255
    for pos in np.ndindex(f.shape):
        a,b,k = float(f[pos]),float(g[pos]),int(j[pos])
        data = pack(a,b,k,fmt)
        x,y = unpack(data,fmt)
        assert pack(x,b if fmt=='G8' else y,k,fmt)==data
        assert int.from_bytes(data[:-1],'big')==int(Fraction(a)*limit+Fraction(1,2))
        assert data[-1]==(int(Fraction(b)*255+Fraction(1,2)) if fmt=='G8' else k)
        decoded[pos] = x,y
        words.append(data)
    return decoded[...,0],decoded[...,1],words


def material(f,g,path):
    from score import stages,alt
    one = stages.material(f,g)
    two = alt.S.material(f,g,'neural')
    first = one['normal'],one['rough']
    second = two[...,:3],two[...,3]
    for a,b in zip(first,second,strict=True):
        assert np.isfinite(a).all() and np.isfinite(b).all()
        np.testing.assert_allclose(a,b,atol=TOL,rtol=0)
    return first if path=='First' else second


def roughness(a,b):
    def change(x):
        return (x[:,0]-x[:,1])-(x[:,2]-x[:,3])
    d,q = change(a),change(b)
    rms = tuple(float(np.sqrt(np.mean(x*x))) for x in (d,q,q-d))
    u,v = [np.einsum('ijk,j->ik',x,[1,-1,-1,1]) for x in (a,b)]
    check = [np.linalg.norm(x)/np.sqrt(x.size) for x in (u,v,v-u)]
    np.testing.assert_allclose(rms,check,atol=TOL,rtol=0)
    return rms


def collect():
    from score import recover,alt
    with redirect_stdout(StringIO()):
        inputs = recover()
        ref = alt.study.inputs()[2]
    source = alt.S.packed(ref)[...,0]
    assert source.shape==(164,2) and np.array_equal(source,source.astype(np.uint8))
    j = source[:,[0,1,0,1]]
    gate = np.array([support(int(k)) for k in j.flat]).reshape(j.shape)
    rows,words,legacy,peaks = {},{},{},{}
    for arm,paths in inputs.items():
        for path,(cont,byte,g) in zip(('First','Second'),paths,strict=True):
            np.testing.assert_allclose(gate,g,rtol=0,atol=TOL)
            for precision,f in [('byte',byte),('continuous',cont)]:
                n,r = material(f,g,path)
                for fmt in ('G8','J8','J16'):
                    x,y,data = records(f,g,j,fmt)
                    words.setdefault((arm,precision,fmt),[]).append(data)
                    if precision=='continuous' and fmt!='J16':
                        count = int(np.count_nonzero(x!=byte))
                        assert legacy.setdefault((path,arm),count)==count
                    v,t = material(x,y,path)
                    if precision=='byte' and fmt!='G8':
                        high = float(np.max(abs(v-n))),float(np.max(abs(t-r)))
                        assert max(high)<=TOL
                        peaks[path,arm,fmt] = high
                    for group in ('all','omit30'):
                        ids = np.arange(164)
                        if group=='omit30':
                            ids = ids[ids!=30]
                        key = (path,group,precision,fmt)
                        rows[key+('normal',arm)] = measure(n[ids],v[ids])[:3]
                        rows[key+('roughness',arm)] = roughness(r[ids],t[ids])
    assert (len(rows),len(peaks),len(legacy),len(words))==(96,8,4,12)
    diffs = {key:sum(x!=y for x,y in zip(a,b,strict=True)) for key,(a,b) in words.items()}
    return rows,diffs,legacy,peaks,collisions(j.flat),collisions(range(256))


def report(rows,diffs,legacy,peaks,seen,full):
    def line(*cells):
        print('| '+' | '.join(map(str,cells))+' |')
    def micro(values):
        return [f'{1e6*x:.6f}' for x in values]
    print('# Replaying frost and coverage at fixed sites\n')
    print('The [protocol](StateReplayPlan.md) retains reference coverage. G8 rounds that coverage, '
          'J8 and J16 retain its source byte. RMS and higher-minus-lower gaps are in millionths. '
          'The accuracy tests require error below original drift at each weight.\n')
    decisions = {}
    for name in ('First','Second'):
        print(f'## {name} reconstruction\n')
        print('| Pairs | Frost | Format | Channel | Weight | Original | Replayed | Error |')
        print('|---|---|---|---|---|---:|---:|---:|')
        for (ev,g,f,k,c,a),values in sorted(rows.items()):
            if ev==name:
                line(g,f,k,c,a,*micro(values))
        print('\n| Pairs | Frost | Format | Channel | Original gap | Replayed gap | Original | Replayed | main | both |')
        print('|---|---|---|---|---:|---:|---|---|---|---|')
        for key in sorted({key[:-1] for key in rows if key[0]==name}):
            gaps,flags = decision(rows[key+('main',)],rows[key+('both',)])
            decisions[key] = flags
            line(*key[1:],*micro(gaps),*flags[:2],*('yes' if b else 'no' for b in flags[2:]))
        ok = all(decisions[name,'all','byte','G8',c]==('increase','increase',True,True)
                 for c in ('normal','roughness'))
        print(f'\nThis reconstruction {"met" if ok else "missed"} the joint G8 criterion.\n')
    disagreements = sum(v!=decisions[('Second',)+k[1:]] for k,v in decisions.items() if k[0]=='First')
    print(f'Decision sets differed in {disagreements} of 24 comparisons. The first path is primary.\n')
    print('## Record checks\n')
    print('| Source | Distinct bytes | Sharing a code | Plateau pairs | Distinct support pairs |')
    print('|---|---:|---:|---:|---:|')
    line('Observed',*seen)
    line('Complete',*full)
    print('\n| Weight | Frost | Format | Record disagreements out of 656 |')
    print('|---|---|---|---:|')
    for k,v in sorted(diffs.items()):
        line(*k,v)
    print('\n| Path | Weight | Legacy frost differences out of 656 |')
    print('|---|---|---:|')
    for k,v in sorted(legacy.items()):
        line(*k,v)
    print('\nMaximum absolute component errors with byte frost, in native units.\n')
    print('| Path | Weight | Format | Normal | Roughness |')
    print('|---|---|---|---:|---:|')
    for k,(a,b) in sorted(peaks.items()):
        line(*k,f'{a:.6e}',f'{b:.6e}')
    print('\nThese records require a fixed decoder and shared inputs. They do not restore physical '
          'state or establish storage savings in a game. Run `python normal-geometry/state_replay_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
