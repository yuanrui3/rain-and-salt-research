"""Synthetic records only. No measurements, credentials or network access."""
from fractions import Fraction
from hashlib import md5
from io import BytesIO

from archive import CELLS, HEADER, checked, collect


def rejected(action, *args):
    try:
        action(*args)
    except ValueError:
        return
    raise AssertionError("bad input accepted")


def run():
    lines = [",".join(HEADER)]
    for t, p, e in CELLS:
        lines.append(f"{t},{e},3,555,0.055,{p},2,1.75,0.70")
    first = lines[1]
    assert len(lines) == 46
    extra = ["loam,4,7,700,0.2,R1,11,1.750,7e-1",
             "L,4,3,555,0.055,R1,2,1.751,0.7",
             "L,4,8,555,0.095,R1,1,1.75,0.70000000000000001",
             "L,3,3,555,0.055,R1,2,,"]
    n, data = collect(lines+extra)
    assert n == 48 and len(data) == 45
    assert data[CELLS[0]] == ((Fraction(7,10),Fraction(7,4)),
                             (Fraction(7,10),Fraction(1751,1000)),
                             (Fraction("0.70000000000000001"),Fraction(7,4)))
    assert (n,data) == collect(lines[:1]+list(reversed(lines[1:]+extra)))
    rejected(collect, lines[1:])
    rejected(collect, lines[:-1])
    rejected(collect, lines+[first+","])
    rejected(collect, lines+extra+[first.replace("1.75","1.76")])
    for idx, wrong in ((0,"mystery"),(5,"R4"),(1,"4.1"),(1,"9"),(1,"-1"),
                       (7,"NaN"),(7,"0.99"),(8,""),(8,"-0.1"),(8,"inf")):
        cells = first.split(",")
        cells[idx] = wrong
        rejected(collect, lines+[",".join(cells)])
    target = md5(b"abc").hexdigest()
    assert checked(BytesIO(b"abc"),3,target) == b"abc"
    for malformed in (b"ab",b"abd",b"abcd"):
        rejected(checked, BytesIO(malformed),3,target)
    print("PASS repeated and shuffled records, 45 cells and 17 rejected inputs")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run()
