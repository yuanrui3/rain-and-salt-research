"""Recount from a separate material evaluation and the deletion summary."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'penalties'))
import verify_influence as independent


def audit():
    with redirect_stdout(StringIO()):
        x, folds, ref, _, _ = independent.study.inputs()
        fitted = independent.study.crossfit(x, folds, ref)
    n = len(folds)
    assert n == 164
    first, second = (independent.fields(fitted[k], ref) for k in ('main', 'both'))
    rows = (HERE/'overlap.txt').read_text().splitlines()[1:]
    assert len(rows) == 4
    summary = (HERE/'summary.txt').read_text().splitlines()
    report = (HERE/'Overlap.md').read_text()
    paper = HERE.parent/'PAPER.md'
    text = (paper if paper.exists() else HERE.parent/'Manuscript.md').read_text()
    for precision, name in [('byte', 'Eight-bit'), ('continuous', 'Continuous')]:
        examples = ((second['ice']-first['ice'] < -1e-9) &
                    (second[precision+'_rough']-first[precision+'_rough'] > 1e-9) &
                    (second[precision+'_normal']-first[precision+'_normal'] > 1e-9))
        for rule, caption in [('full', 'Scoring and training'), ('fixed', 'Scoring only')]:
            prefix = f'{precision} {rule} '
            raw, = [r.split() for r in summary if r.startswith(prefix)]
            omitted = [] if raw[-1] == 'none' else list(map(int, raw[-1].split(',')))
            a = int(examples.sum())
            b = len(omitted)
            assert n-b == int(raw[2]) and omitted == sorted(set(omitted))
            ids = [j for j in omitted if examples[j]]
            k = len(ids)
            if precision == 'byte' and rule == 'full':
                assert (a, b, k) == (12, 38, 3)
                assert f'Only three of the {b} eight-bit failures' in text
                assert f'just the {a} individual examples would have missed the other {b-k}' in text
            if precision == 'continuous':
                assert omitted == ([30, 106] if rule == 'full' else [30])
                assert ids == [30] and 'one of the two failures involved an individual example' in text
            counts = [k, a-k, b-k, n-a-b+k]
            bounds = [max(0, a+b-n), min(a, b)]
            info = ','.join(map(str, ids)) or 'none'
            assert prefix+' '.join(map(str, counts+bounds))+' '+info in rows
            stem = f'| {name} | {caption} | '
            assert stem+' | '.join(map(str, counts))+' | '+info.replace(',', ', ').capitalize()+' |' in report
            assert stem+f'{a} | {b} | '+('0' if bounds[1] == 0 else f'{bounds[0]}–{bounds[1]}')+' |' in report
    assert 'only three' in report and 'other 35' in report and 'pair 106' in report


if __name__ == '__main__':
    audit()
    print('PASS four storm intersections, margins, index lists and both report tables')
