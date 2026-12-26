"""Entry point for the predeclared optional pulse comparison."""
from order_score import compare,describe
from reverse_choices import check_report
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'return-risk'))
from risk_evaluation import reconstruct,partitions,M
from endpoint_bytes import CAP


def run():
    assert M==2**32-1 and M%15==0 and CAP==45247
    branches = {m:reconstruct(m)[0] for m in (2,3,4)}
    assert sum(len(d[0]) for d in branches.values())==243031
    edges,_ = partitions(list(branches.values()))
    assert len(edges)==2219 and all((e*M).denominator==1 for e in edges)
    points = tuple(int(e*M) for e in edges[1:-1])
    rows,upper = compare(branches,points,M,M//15)
    assert rows[0].records==2218 and rows[0].size==8868
    report = describe(rows,upper,CAP)
    check_report(report,branches,points,M,M//15,CAP)
    return report


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    print(run())
