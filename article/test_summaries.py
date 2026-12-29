"""Reconcile the front page, abstract and supplement with the scored deletions."""
from decimal import Decimal as D
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parents[1]
TOL = D("1e-9")


def rows(path):
    return [s.split() for s in (ROOT/path).read_text().splitlines()]


def evidence():
    with (ROOT/"deletion/scores.txt").open() as source:
        raw = list(csv.DictReader(source, delimiter=" "))
    records = {(int(r["index"]), r["channel"]): r for r in raw}
    n = len({int(r["index"]) for r in raw})
    assert len(records) == len(raw) == 5*n
    rates, losses = {}, {}
    for channel in ("ice", "byte_rough", "byte_normal", "continuous_rough", "continuous_normal"):
        cells = [records[i, channel] for i in range(n)]
        original, = {(D(r["all_main"]), D(r["all_both"])) for r in cells}
        rates[channel] = (original[1]/original[0]-1)*100
        direction = -1 if channel == "ice" else 1
        assert direction*rates[channel] > 0
        for kind in ("fixed", "full"):
            flips = set()
            for i, r in enumerate(cells):
                d = D(r[kind+"_both"])-D(r[kind+"_main"])
                assert abs(d) > TOL
                if direction*d < 0:
                    flips.add(i)
            losses[channel, kind] = flips
    assert not losses["ice", "full"] and not losses["ice", "fixed"]
    assert not losses["byte_rough", "fixed"] and not losses["byte_normal", "fixed"]
    byte = losses["byte_rough", "full"] | losses["byte_normal", "full"]
    removed, = losses["continuous_rough", "fixed"]
    assert losses["continuous_normal", "fixed"] == {removed}
    assert losses["continuous_rough", "full"] == losses["continuous_normal", "full"]
    remaining = n-len(losses["continuous_normal", "full"])
    data = rows("penalties/weather.txt")
    errors = {r[1]: D(r[6]) for r in data if r[0] == "errors" and r[2] == "average"}
    arms = [row[0] for row in rows("penalties/results.txt")[1:] if len(row) == 6
            and row[0] in ("main", "both", "scaled", "endpoint", "history", "schedule")]
    assert len(set(arms)) == 6 and all(errors["coarse"] < errors[m] for m in arms)
    assert errors["main"] < errors["both"] < errors["scaled"]
    counts = {r[1]: int(r[-2]) for r in data if r[0] == "counts" and r[1] != "method"}
    trace = rows("penalties/trace.txt")
    assert ["pairs", str(n), "branches", str(2*n), "schedule", "cells", str(4*n)] in trace
    assert ["reject", "cover", "gate"] in trace
    pool = int(rows("transition/results.txt")[0][1])
    assert n == sum(int(x.split("=")[1]) for x in rows("observations/results.txt")[1][3:])
    return n, pool, rates, len(byte), remaining, removed, counts


def check(data, page, main, extra):
    n, pool, rates, flips, remaining, removed, counts = data
    abstract = main.split("## Abstract")[1].split("## 1.")[0]
    assert f"{n} previously inspected pairs from {pool} synthetic pond training pairs" in page
    assert f"{n} eligible pairs came from {pool} synthetic pond training pairs" in extra
    for text in (page, abstract):
        assert "weight on the interaction between weather order and update timing" in text
        assert "reference coverage" in text
        assert f"{flips} of {n}" in text and "more accurately than all six" in text
        assert f"by {-rates['ice']:.1f}%" in text
    assert f"roughness drift rose by {rates['byte_rough']:.1f}%" in page
    assert f"normal drift rose by {rates['byte_normal']:.1f}%" in page
    for representation in ("byte", "continuous"):
        rough, normal = (rates[representation+"_"+k] for k in ("rough", "normal"))
        assert f"by {rough:.1f}% and {normal:.1f}%" in abstract
    assert "reference coverage map for each branch" in extra
    assert f"on {counts['both']} of {2*n} branches with the higher weight and {counts['main']} with the lower" in extra
    assert f"both material drifts still rose in {n-flips} comparisons" in extra
    assert f"both rose in {remaining}" in extra
    assert f"eight-bit material comparison in {flips} cases" in extra
    assert f"removing pair {removed} from scoring alone reversed both" in page
    assert "Its error against a common reference rose slightly." in abstract
    weather = rows('penalties/weather.txt')
    drift = {r[1]: D(r[-1]) for r in weather if r[:1]==['modes'] and r[2]=='ice'}
    error = {r[1]: D(r[6]) for r in weather if r[:1]==['errors'] and r[2]=='average'}
    delta = 1000*(drift['main']-drift['both'])
    ratio = error['both']/error['coarse']
    assert f'({delta:.3f} µm)' in abstract and f'{ratio:.2f} times the solver' in abstract
    weights = {r[0]: list(map(D, r[1:5])) for r in rows('penalties/results.txt')
               if r[0] in ('main','both')}
    assert weights['main'][:3] == weights['both'][:3]
    assert weights['both'][3] == 9*weights['main'][3] and 'ninefold' in abstract
    assert 'failed the planned joint criterion' in abstract
    fits = [r for r in rows('fold-choice/feature-draw.txt') if len(r)==10 and r[0].isdigit()]
    assert len(fits)==len({(r[0],r[1]) for r in fits})==64
    assert all(min(D(r[8]), D(r[9]))>error['coarse']+TOL for r in fits)
    assert 'Both fits had larger errors than the uncorrected solver in all 64.' in abstract

    assert "failed the planned joint criterion" in extra
    # Separate rounding from masking and verify the scope of the contact evidence.
    visibility = rows('visibility/results.txt')
    assert ['all','328','6','6','6','6'] in visibility
    assert ['changed_raw','closed','tied','6'] in visibility
    affected = {(r[1],r[2]):int(r[3]) for r in visibility if r[0]=='input'}
    assert affected == {('raw','open'):6, ('byte','open'):0,
                        ('raw','reference'):0, ('byte','reference'):0}
    measured = [r for r in visibility if r[:4]==['render','byte','reference','neural']]
    assert {r[4] for r in measured} == {'rough','normal'}
    assert all(D(r[6])==0 for r in measured)
    pilot = (ROOT/'contact/PilotResults.md').read_text()
    assert 'No image was rendered' in pilot and 'explicitly retains plastic deformation' in pilot
    end = main.split('### What would justify either learned component?')[1].split('## Reproducibility')[0]
    assert 'Rounding alone hid all six changes. The coverage gate alone did too.' in end
    assert 'No image was rendered.' in end and 'retained the indentation by construction' in end



if __name__ == "__main__":
    facts = evidence()
    docs = [(ROOT/f).read_text() for f in ("README.md", "PAPER.md", "SUPPLEMENT.md")]
    check(facts, *docs)
    for index, phrase in ((0, "16.5%"), (0, "38 of 164"), (0, "removing pair 30"),
                          (1, "reference coverage"), (1, "7.9%"), (1, "interaction between"),
                          (1, "0.101 µm"), (1, "5.09 times"), (1, "ninefold"),
                          (1, "failed the planned joint criterion"), (1, "solver in all 64"), (1, "Rounding alone hid"), (1, "No image was rendered."),
                          (2, "67 of 328"), (2, "in 126 comparisons"), (2, "both rose in 162")):
        altered = docs.copy()
        altered[index] = altered[index].replace(phrase, "?")
        try:
            check(facts, *altered)
        except AssertionError:
            continue
        raise AssertionError(phrase)
    print(f"All {5*facts[0]} deletion rows, three summaries and sixteen rejected edits verified")
