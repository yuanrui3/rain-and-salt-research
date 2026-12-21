"""Display-only correction on the original recorded histories."""
import numpy as np
import pole_mask
from visit_stream import encode, decode, MODES
from visit_score import SCHEDULES, EPS, number
from visit_audit import replay
from normal_pair import metrics

GROUPS = ('neither','omission','stamp','both')


def branch(source,mode):
    raw,shown = encode(source,mode)
    full = pole_mask.write(source,mode)
    assert full[:-112]==raw
    np.testing.assert_array_equal(decode(raw),shown)
    np.testing.assert_array_equal(pole_mask.decode(full,False),shown)
    np.testing.assert_allclose(replay(raw,source,mode),shown,atol=2e-14,rtol=0)
    after = pole_mask.decode(full)
    bits = np.stack([pole_mask.read(full[len(raw)+i*28:len(raw)+(i+1)*28])
                     for i in range(4)])
    np.testing.assert_array_equal(bits,(source==pole_mask.POLE).all(axis=2))
    if np.any(shown[:,:,2]<=0) or np.any(after[:,:,2]<=0):
        raise ValueError('nonpositive normal')
    return len(raw),len(full),shown,after,bits


def local(original,observed):
    e = observed-original
    end = np.sqrt(np.mean(np.sum(e*e,axis=2),axis=0))
    response = np.linalg.norm(e[1]-e[0],axis=1)
    return end,response


def compare(key,source,before,after,mask):
    tags = mask[0].astype(int)+2*mask[1].astype(int)
    end0,d0 = local(source,before)
    end1,d1 = local(source,after)
    assert np.all(end1<=end0+EPS)
    up,down = d1-d0>EPS,d0-d1>EPS
    single = (tags==1)|(tags==2)
    reversal = single & (end0-end1>EPS) & up
    E,D,_,_ = metrics(source,before)
    F,G,_,_ = metrics(source,after)
    first = int(np.flatnonzero(reversal)[0]) if reversal.any() else -1
    yield f'cell {key} '+ ' '.join(number(x) for x in (E,F,D,G))+(
        f' {single.sum()} {reversal.sum()} {first}')
    for i,name in enumerate(GROUPS):
        select = tags==i
        count = select.sum()
        improved = down[select].sum()
        worse = up[select].sum()
        ties = count-improved-worse
        part = np.sum((d1[select]**2-d0[select]**2))/221
        yield (f'part {key} {name} {count} {improved} {ties} {worse} '
               f'{reversal[select].sum()} {number(part)}')
    if key=='analytic Commit Early 8':
        yield 'primary '+('reversal' if reversal.any() else 'absent')


def evaluate(label,maps):
    for mode in MODES:
        for schedule,times in SCHEDULES.items():
            key = f'{label} {mode} {schedule}'
            seq = np.stack([maps[t] for t in times])
            a,b = [branch(seq[:,j],mode) for j in (0,1)]
            yield f'bytes {key} {a[0]} {a[1]} {b[0]} {b[1]}'
            for i,t in enumerate(times):
                pairs = [np.stack((a[k][i],b[k][i])) for k in (2,3,4)]
                yield from compare(f'{key} {t}',seq[i],*pairs)


def main():
    from trace import inputs
    from visit_verify import main as original_check
    # The original study must reproduce before any corrected score is written.
    import contextlib,sys
    with contextlib.redirect_stdout(sys.stderr):
        original_check()
    reference = {(m,t):v.copy() for t,m,v in inputs() if t in (2,3,7,8,14)}
    assert len(reference)==15
    for m in ('analytic','table','neural'):
        for line in evaluate(m,{t:reference[m,t] for t in (2,3,7,8,14)}):
            print(line)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
