"""Independent moment and threshold calculations for the two-frame cue."""
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cue import experiment


def closed_form(k):
    # The posteriors on a positive flag are 4/5 and 4/13. A correction
    # bounded by 1/16 cannot move either across 1/2. The alarm is Y AND Z.
    event = Q(1331, 27648) if k == 'A' else Q(81, 1024)
    loss = Q(21, 260)  # E[X(1-c)] for the calibrated posterior
    rates = (Q(1, 4),) + (Q(1, 16),) * 6
    rows = {'current': (loss, *rates)}
    # E[(X-c_prev)^2] = 2 Var(X) - loss - 2 Cov(X,c_prev).
    pcov = Q(37, 65) / 8 if k == 'A' else Q()
    miss, false = (Q(27, 64), Q(23, 192)) if k == 'A' else (Q(49, 64), Q(15, 64))
    rows['previous'] = (Q(3, 8) - loss - 2*pcov, miss, false,
                        Q(3, 4), Q(1, 16), Q(1, 16), Q(1, 16), Q(15, 64))
    # Conditional-mean differences given the sticky state. Adjacent
    # covariance factors into two differences times the lag covariance.
    lag = Q() if k == 'C' else Q(1, 8)
    residual = Q(28, 65) if k == 'A' else -Q(21, 65)
    joint = Q(7, 16)**2 + lag * Q(3, 4)**2
    moments = {}
    for rule, target in [('history', 'A'), ('random', None), ('nuisance', 'B')]:
        slope = Q() if target is None else Q(2, 7) if target == k else -Q(3, 14)
        a = lag * slope * residual
        b = Q(195, 784) * joint - lag * slope * Q(3, 4) / 14
        moments[rule] = a, b
        rows[rule] = (loss - a / 8 + b / 256, *rates)
    return event, rows, moments


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    results = experiment()
    assert results == {k: closed_form(k) for k in 'ABC'}
    print('PASS 120 scores, 3 event masses and 18 moments')
    for name, (event, rows, moments) in results.items():
        print(name, 'event', event, 'Brier miss false_alarm clear0 clear1 clear2 clear3 clear_mean')
        for rule, scores in rows.items():
            print(rule, *scores, 'moments', *moments.get(rule, ()))


if __name__ == '__main__':
    check()
