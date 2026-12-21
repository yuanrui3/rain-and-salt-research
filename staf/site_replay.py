"""Aggregate site checks. Only --source reads a pinned archive on stdin."""
import sys
from site_quartic import evaluate


def report(points):
    general, decisions, safe = evaluate(points)
    out = [f'Affinely independent quartets {general}/15',
           'relative_radius six_lamp_test safe_quartets']
    for radius,decision,n in zip(('0','0.01','0.05'),decisions,safe,strict=True):
        out.append(f'{radius} {decision} {n}/15')
    return '\n'.join(out)


def test():
    points = [(100,0,1),(0,100,1),(-100,0,1),(0,0,100),(0,-101,3),(100,34,4)]
    assert report(points).splitlines() == [
        'Affinely independent quartets 15/15','relative_radius six_lamp_test safe_quartets',
        '0 certified 9/15','0.01 zero 6/15','0.05 unresolved 2/15']
    print('PASS aggregate format on invented points')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    if not sys.argv[1:]:
        test()
    elif sys.argv[1:] == ['--source']:
        from light_check import source
        points = source(sys.stdin.buffer.read(1260408))
        print(report(points.tolist()))
    else:
        raise SystemExit('Use --source with the original specification on stdin or omit for synthetic checks')
