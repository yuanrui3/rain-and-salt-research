"""Reconstruct collision counts without using the scoring routine."""
import json
from pathlib import Path


def independent(path):
    counts = [0]*4
    with path.open() as stream:
        for i in range(512):
            first,second = json.loads(next(stream)),json.loads(next(stream))
            assert first[:2]==second[:2]==[i,'train']
            x,a,b = first[4][0]
            y,c,d = second[4][0]
            if min(255,int(256*x)) != min(255,int(256*y)):
                continue
            if [a,b]==[c,d]:
                index = 0
            elif sorted([a,c])==sorted([b,d]):
                index = 1 if a==b else 2
            else:
                index = 3
            counts[index] += 1
    return counts


def report(text,checks):
    lines = text.splitlines()
    assert len(lines)==3
    assert lines[0].split()=='step heights0 heights1 heights2 heights3 collisions identical static reversed unattainable'.split()
    table = []
    for row,step,check in zip(lines[1:],(2,10),checks,strict=True):
        s,h0,h1,h2,h3,n,a,b,c,d = map(int,row.split())
        assert s==step and all(5<=h<=64 for h in (h0,h1,h2,h3))
        assert [a,b,c,d]==check and sum(check)==n and 0<=n<=512 and min(check)>=0
        table.append(f'| {step} s | {n} | {a} | {b} | {c} | {d} |')
    count = checks[0][-1]
    result = ('At least one collision ruled out an exact midpoint.' if count
              else 'The test found no obstruction in the primary comparison.')
    return f"""# Can one frost pair reproduce a midpoint?

**{result}** In the two-second replay, {count} of {sum(checks[0])} nights with identical arrival bytes had a midpoint outside the response set of the analytic material.

| Replay | Collisions | Identical endpoint pairs | Both static | Reversed | Unattainable |
|---|---:|---:|---:|---:|---:|
{table[0]}
{table[1]}

Each collision gives the same input to a predictor under two weather orders. The predictor chooses one parked frost level and one idling frost level for both histories. We ask how well that single pair could reproduce the two defrost responses, even with the targets available when choosing the pair.

For **mean distance**, choosing either target attains half the separation. For **worst-case distance**, attaining that same value requires the exact midpoint. The [five-site argument](ChordPlan.md) classifies when the midpoint is attainable using the joint frost and roughness response. The columns are exclusive, with identical pairs counted first.

The [archive](chord.txt) records the distinct heights on each surface. The [scorer](chord_score.py) checks the material formula at every endpoint, enumerates cancelling atoms and reverses the labels. A separate reader checks endpoint multisets directly. Both replays use the same 512 synthetic training nights.

A strict gap can be arbitrarily small. This calculation does not measure its size or establish visibility, and the analytic proof does not cover a learned material.
"""


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    here = Path(__file__).resolve().parent
    checks = [independent(here.parent/name) for name in ('finer.jsonl','pairs.jsonl')]
    print(report((here/'chord.txt').read_text(),checks),end='')
