"""Validate rational enclosure components independently of the decision function."""
from fractions import Fraction as F
from pathlib import Path
import re


def require(ok):
    if not ok:
        raise ValueError('inconsistent integer audit')


def parse(raw):
    lines = raw.splitlines()
    require(len(lines)==7)
    require(re.fullmatch(r'triplets [0-9a-f]{64}',lines[0]) is not None)
    result = {}
    for i,w in ((1,'5'),(4,'0')):
        model, grid, maximum = [s.split() for s in lines[i:i+3]]
        require(model[:2]==['model',w] and len(model)==6)
        require(grid[:2]==['grid',w] and len(grid)==5)
        require(maximum[:2]==['maximum',w] and len(maximum)==5)
        k = int(model[2])
        ka,kb,b = map(F,model[3:])
        require(0 < k <= 6*221 and ka <= kb and b > 0)
        for x in (ka,kb,b):
            require((x*(1<<80)).denominator==1)
        position = int(grid[2])
        require(0 <= position < 16385)
        guard, interpolation = map(F,grid[3:])
        lo,hi = map(F,maximum[2:4])
        # Independently expand all error terms with the declared bit counts.
        unit = F(1,2**42)
        per_norm = F(27,2**25) + F(3,2**16) + F(5,2**22)
        require(guard == 20*k*unit + (b + 2*k*unit)*per_norm)
        # Check the rounded pi endpoint against a separate decimal enclosure.
        a = F('3.141592653589793238462643383279')
        z = a+F(1,10**20)
        require(5*b*a*a/(8*128**2) <= interpolation <= 5*b*z*z/(8*128**2))
        peak = lo-ka+guard
        require(peak == hi-kb-guard-interpolation)
        require((peak * (1<<64)).denominator==1)
        tag = maximum[4]
        tolerance = F(1,10**12)
        expected = 'win' if hi < -tolerance else 'witness' if lo > tolerance else 'unresolved'
        require(tag == expected)
        result[w] = k,position,guard,interpolation,lo,hi,tag
    return result


def scaled(x, upper):
    # Display millionths to eight places, keeping the interval outward.
    t = -((-x*10**14)//1) if upper else (x*10**14)//1
    return ('−' if t < 0 else '') + f'{abs(t)//10**8}.{abs(t)%10**8:08d}'


def report(raw):
    data = parse(raw)
    statements = {
        'win': 'Even the upper limit on the largest gap is below the negative threshold. Area wins across the restricted domain.',
        'witness': 'At least one grid axis gives a loss for Area above the positive threshold.',
        'unresolved': 'The bounds do not decide the restricted comparison.'}
    lines = ['# Can rounding account for the upward-axis result?', '',
             '**At 5 mm.** '+statements[data['5'][-1]], '',
             '**At the centre sample.** '+statements[data['0'][-1]], '',
             'The [earlier numerical comparison](TiltResults.md) used a fixed rounding allowance. The [independent audit](IntegerPlan.md) derives an allowance for each width from integer calculations. Both examine the same analytic stamp at eight seconds. The unrestricted comparison still [failed for the downward hemisphere](HorizonResults.md).', '',
             '## What the interval means', '',
             'The gap is the mean squared error of the diffuse stamp response with Area minus the error with Original. Both use 672 bytes. We bound its **maximum** over all lighting hemisphere axes at or above the equator. The comparison averages over directions within each hemisphere. Individual lamps can behave differently.', '',
             'The lower limit comes from one grid direction. The upper limit covers all 16,385 sampled axes and the space between them. All four error columns are multiplied by a million and rounded outward. Decisions use the exact fractions with a threshold of 10⁻¹² before scaling.', '',
             '| Width | Collected vectors | Grid index | Rounding budget | Interpolation budget | Lower | Upper | Decision |',
             '|---|---:|---:|---:|---:|---:|---:|---|']
    for w,(k,index,guard,margin,lo,hi,tag) in data.items():
        lines.append(f'| {w} mm | {k} | {index} | {scaled(guard,True)} | {scaled(margin,True)} | {scaled(lo,False)} | {scaled(hi,True)} | {tag} |')
    lines.extend(['', '## Reproduction boundary', '',
                  'The [archive](integer.txt) contains the exact bounds and input digest. Each input is the exact binary64 triplet from the frozen replay, normalized in real arithmetic. A change in those bytes requires a separate check. The bounds do not cover how the original surface or the encoded bytes were produced.', '',
                  'The [scorer](integer_score.py) checks integer overflow before grid evaluation. A [scalar calculation](integer_audit.py) reproduces the selected integer sum and compares a direct angular evaluation at that axis with the sample interval. The [report checker](integer_report.py) reconstructs the rounding budget and recovers the same grid value from both limits.', '',
                  'For the full replay, run `python -B normal-geometry/integer_score.py` and compare its output byte for byte with the archive. To isolate the integer check, run `python -B normal-geometry/integer_input.py`. It verifies the [stored triplets](integer_input.csv) against the digest and reconstructs all spatial weights independently. A difference in regenerated input bytes prevents an exact replay even if the stored-input check passes. This is an offline verification on one synthetic patch. It measures neither visual quality nor runtime rendering cost.'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(report(Path(__file__).with_name('integer.txt').read_text()), end='')
