"""Audit the whole finite tilt grid on the independent angular replay."""
from collections import defaultdict
from pathlib import Path
import math
from unittest.mock import patch
import verify

GRID=(0.,)+tuple(2.**(j/4) for j in range(-80,65))
NEG=-math.inf


def close(a,b):
    if a==b==NEG:
        return
    assert math.isfinite(a) and math.isfinite(b)
    assert abs(a-b)<=1e-8+1e-12*max(abs(a),abs(b)), (a,b)


def minimum(blocks,bound,tilt):
    # Reorient from the independently reconstructed signed gaps.
    mu=math.fsum(map(math.fsum,blocks))/(len(blocks)*len(blocks[0]))
    assert abs(mu)>verify.EPS
    values=[[v if mu>0 else -v for v in row] for row in blocks]
    if math.fsum(map(min,values))>len(values)*verify.EPS:
        assert (bound,tilt)==('-inf','-')
        return NEG,0.
    t=float(tilt)
    assert any(math.isclose(t,u,abs_tol=0.,rel_tol=1e-13) for u in GRID)
    best=min(verify.scalar_limit(values,u) for u in GRID)
    at_t=verify.scalar_limit(values,t)
    close(best,float(bound))
    close(best,at_t)
    return best,abs(best-float(bound))


def audit():
    reference=verify.check
    records=defaultdict(list)
    def full(blocks,columns):
        selected,failed=reference(blocks,columns)
        best,discrepancy=minimum(blocks,*columns[3:5])
        close(best,selected)
        records[len(blocks)].append((best,discrepancy))
        # Recompute the original six family checks using the new minima.
        return best,failed
    with patch.object(verify,'check',full):
        verify.main()
    assert set(records)=={1,4,512}
    output=[]
    for count,rows in sorted(records.items()):
        assert len(rows)==24
        finite=sum(math.isfinite(v) for v,_ in rows)
        error=max(e for _,e in rows)
        output.append((count,finite,len(rows)-finite,error))
    return output


def controls():
    tie=[[verify.EPS,.25,.25,.25]]
    best=math.log10(.25)
    close(minimum(tie,str(best),'65536')[0],best)
    assert minimum([[1.,1.]],'-inf','-')==(NEG,0.)
    for bad in [('0','0'),(str(best),'0'),(str(best),'65535'),('-inf','-')]:
        try:
            minimum(tie,*bad)
        except (AssertionError,ValueError):
            continue
        raise AssertionError(('accepted invalid report',bad))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    controls()
    rows=audit()
    report=Path(__file__).with_name('GridAudit.md').read_text()
    assert [(n,f,i) for n,f,i,_ in rows]==[(1,8,16),(4,8,16),(512,20,4)]
    for n,f,i,error in rows:
        assert f'| {n} | {f} | {i} |' in report
        print(n,f,i,error)
