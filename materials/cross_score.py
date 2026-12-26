"""Render all sixteen signed differences under CrossPlan.md."""
from pathlib import Path
import numpy as np
from crossing import classify, paired

PHASES = range(100, 104)
METHODS = ('reference', 'procedural', 'linear')


def score(field, archive):
    rng = np.random.default_rng(1947)
    draws = [rng.random((4096, 2)) for _ in PHASES]
    errors = np.empty((4, 4, 2))
    for i, phase in enumerate(PHASES):
        for j, uv in enumerate(draws):
            endpoints = [[field(uv, f, phase, mode) for f in (.15, .95)]
                         for mode in METHODS]
            if np.shape(endpoints) != (3, 2, 4096):
                raise ValueError("Incorrect number of samples")
            errors[i,j] = paired(*endpoints)
            if i == j:
                for mode, value in zip(METHODS[1:], errors[i,j]):
                    entry, = [line.split()[-1] for line in archive
                              if line.split()[:2] == [str(phase), mode]]
                    if not abs(value - float(entry)) <= 5.01e-8:
                        raise ArithmeticError(f"Archive mismatch at {phase} {mode}")
    return errors[:,:,0] - errors[:,:,1]


def report(x):
    decision = classify(x)
    print('# Does the exception follow the phase or the sampled locations?')
    print()
    print(f'**Decision under the [published rule](CrossPlan.md) — {decision}.**')
    print()
    print('Each entry is the quadratic error minus the linear error in roughness change. '
          'Positive values favor the linear fit. Rows give material phases and columns '
          'give the original UV draws. The diagonal was known before crossing.')
    print()
    print('| Phase / draw | 100 | 101 | 102 | 103 | Mean |')
    print('|---|---:|---:|---:|---:|---:|')
    for label, row in zip([*PHASES, 'Mean'], [*x, x.mean(axis=0)]):
        print(f'| {label} | ' + ' | '.join(f'{v:+.12f}' for v in [*row, row.mean()]) + ' |')
    print()
    print('All eight diagonal method errors matched the rounded archive. '
          'Both orders of subtraction agreed within the planned tolerance. '
          'The cells reuse the same points and material phases. '
          'These comparisons describe one synthetic calibration.')
    print()
    print('Run `python materials/cross_score.py` to regenerate this table.')


if __name__ == '__main__':
    from ice import evaluate, load_model
    model = load_model()
    def field(uv, frost, phase, mode):
        return evaluate(uv, frost, phase, 1, model, mode)[:,3]
    archive = Path(__file__).with_name('results.txt').read_text().splitlines()
    report(score(field, archive))
