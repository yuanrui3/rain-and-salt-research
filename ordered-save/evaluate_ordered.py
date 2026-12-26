"""Rebuild the fixed grid and verify the byte layout without revising the fit."""
from layout_report import charges,report
from evaluate_grid import rebuild
from solve import solve


def evaluate():
    path,intervals = rebuild()
    found = []
    def inspect(records,hits):
        assert not hits and len(records)==30723 and records[-1][0]==2**32-1
        stats = charges(records,32)
        assert stats['Raw']==245780
        found.append(report(len(records),32,stats))
    result = solve(path,(0,1,2),2,intervals,2**32-1,inspect)
    assert result==(30723,0,10,30723,None) and len(found)==1
    return found[0]


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(evaluate())
