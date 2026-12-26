"""Constrained table sizes from the same certified forecast paths."""
from solve import solve
from storage_check import check as check_storage
from direct_table import verify_table
from grid_report import certified_spacing,report
from score import branch
from joint import combine

BITS = (16,24,32,48)
MINIMA = {1:51574,2:27217}
BUDGET = 45247


def rebuild():
    detail,chains = zip(*(branch(m) for m in (2,3,4)),strict=True)
    assert [d[:2] for d in detail]==[(73333,63613),(95333,86748),(102660,92673)]
    path,shared = combine(chains)
    assert shared==0 and len(path)==243031
    intervals = sorted((lo,hi) for chain in chains for lo,hi,times in chain)
    assert len(intervals)==len(path)
    return path,intervals


def run():
    path,intervals = rebuild()
    spacing,p = certified_spacing(intervals)
    results = {}
    for r in MINIMA:
        results[r] = {}
        for bits in BITS:
            m = 2**bits-1
            def inspect(records,hits):
                check_storage(records,bits)
                # Post-collection check of the smallest passing table.
                if (r,bits)==(2,32):
                    assert hits==0
                    assert verify_table(records,bits,r)==r
            row = solve(path,(0,1,2),r,intervals,m,inspect)
            edge,aligned,missing,count,reason = row
            if bits>=p:
                assert not missing
            if count is not None:
                assert count>=MINIMA[r]
            if r==2:
                assert (aligned,missing)==results[1][bits][1:3]
                if results[1][bits][3] is not None:
                    assert count is not None and count<=results[1][bits][3]
            results[r][bits] = row
    return report(results,spacing,p,MINIMA,BUDGET)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(run())
