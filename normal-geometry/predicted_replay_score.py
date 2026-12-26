"""Score packed records using coverage generated independently per schedule."""
from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
from pathlib import Path
import numpy as np
from predicted_replay import summarize,support_changes
from state_replay_score import material,measure,roughness,records,TOL,report as prior_report


def inputs():
    from score import stages,alt,recover
    with redirect_stdout(StringIO()):
        previous = recover()
        folds,scores,_ = stages.pairs.predictions()
        design,groups,ref,_,_ = alt.study.inputs()
        other = alt.study.crossfit(design,groups,ref)
    np.testing.assert_array_equal(folds,groups)
    assert len(folds)==164 and folds[30]==3
    reference = alt.S.packed(ref)[...,0][:,[0,1,0,1]]
    for arm,state,_,_ in scores:
        if arm not in ('main','both'):
            continue
        for path,q,(cont,byte,_) in zip(('First','Second'),(state,other[arm]),previous[arm],strict=True):
            assert q.shape==(164,4,2)
            copies = [x.copy() for x in (q,cont,byte)]
            packed = alt.S.packed(q)
            j = packed[...,0]
            g = alt.S.smooth((j/255.-.04)/.90)
            np.testing.assert_array_equal(packed[...,2]/255.,byte)
            np.testing.assert_allclose(.85*q[...,1]*alt.S.smooth(alt.S.mm(q)/1.6),cont,atol=TOL,rtol=0)
            yield path,arm,q,j,g,reference,cont,byte
            for before,after in zip(copies,(q,cont,byte),strict=True):
                np.testing.assert_array_equal(before,after)


def inspect(q,j,words):
    assert len(words)==j.size==656
    assert all(len(w)==2 and w[1]==k for w,k in zip(words,j.flat,strict=True))
    return summarize((w[1],w[0],max(0.,-h),r)
                     for w,(h,r) in zip(words,q.reshape(-1,2),strict=True))


def collect():
    from state_replay_score import collisions
    rows,words,legacy,peaks,checks = {},{},{},{},{}
    sources = set()
    for path,arm,q,j,g,ref,cont,byte in inputs():
        sources.update(map(int,j.flat))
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
                    if fmt=='J8':
                        mixed = [bytes((w[0],int(k))) for w,k in zip(data,ref.flat,strict=True)]
                        checks[path,arm] = support_changes(j),inspect(q,j,data),inspect(q,ref,mixed)
                for group in ('all','omit30'):
                    ids = np.arange(164)
                    if group=='omit30':
                        ids = ids[ids!=30]
                    key = path,group,precision,fmt
                    rows[key+('normal',arm)] = measure(n[ids],v[ids])[:3]
                    rows[key+('roughness',arm)] = roughness(r[ids],t[ids])
    assert (len(rows),len(peaks),len(legacy),len(words),len(checks))==(96,8,4,12,4)
    diffs = {key:sum(x!=y for x,y in zip(a,b,strict=True)) for key,(a,b) in words.items()}
    return (rows,diffs,legacy,peaks,collisions(sources),collisions(range(256))),checks


def table(text):
    found = {}
    for line in text.splitlines():
        if line.startswith('## Second'):
            break
        if line.startswith('| all | byte | G8 |'):
            cells = [v.strip() for v in line.split('|')[1:-1]]
            if len(cells)==8:
                found[cells[3],cells[4]] = Decimal(cells[-1])
    assert len(found)==4
    return found


def report(results,checks):
    out = StringIO()
    with redirect_stdout(out):
        prior_report(*results)
    body = out.getvalue()
    assert '## First reconstruction' in body and 'These records require' in body
    body = body[body.index('## First reconstruction'):body.index('These records require')]
    baseline = table(Path(__file__).with_name('StateReplayResults.md').read_text())
    current = table(body)
    print('# Replaying predicted coverage and frost\n')
    print('The [protocol](PredictedReplayPlan.md) uses each prediction’s own coverage. '
          'G8 rounds coverage. J8 and J16 retain its source byte. Scores and gaps use millionths. '
          'Accuracy requires error below original drift at each weight.\n')
    print(body.rstrip())
    print('\n## Change in G8 error with byte frost\n')
    print('First path, all pairs. Differences use displayed values. The targets change too.\n')
    print('| Channel | Weight | Reference | Predicted | Difference |')
    print('|---|---|---:|---:|---:|')
    for (c,a),v in sorted(current.items()):
        u = baseline[c,a]
        print(f'| {c} | {a} | {u:.6f} | {v:.6f} | {v-u:.6f} |')
    print('\n## Joint byte checks\n')
    print('Each row checks 656 records. A mismatch compares both bytes with the exact prediction formula. '
          'A mixed record uses reference coverage and may differ by design. Indices start at zero.\n')
    print('| Path | Weight | Source | Distinct | Invalid | First invalid | Mismatch | First mismatch |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for (p,a),(_,own,mixed) in sorted(checks.items()):
        for source,items in [('predicted',own),('mixed',mixed)]:
            print('| '+' | '.join(map(str,(p,a,source,*items)))+' |')
    print('\n| Path | Weight | Schedule changes in predicted coverage byte out of 328 |')
    print('|---|---|---:|')
    for (p,a),(count,_,_) in sorted(checks.items()):
        print(f'| {p} | {a} | {count} |')
    print('\nThe records reconstruct fixed-site material inputs. They cannot resume simulation. '
          'Run `python normal-geometry/predicted_replay_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
