"""Verify the short paper against the numerical archives, including refitted signs."""
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paper = (root / 'article/ShortPaper.md').read_text()


def rows(name):
    return [line.split() for line in (root / name).read_text().splitlines() if line]


weather = rows('penalties/weather.txt')
assert weather[0][:7] == ['pairs', '164', 'folds', '45', '42', '39', '38']
drift = {(r[1], r[2]): float(r[-1]) for r in weather if r[0] == 'modes' and r[1] != 'method'}
errors = {r[1]: list(map(float, r[3:])) for r in weather if r[0] == 'errors' and r[2] == 'average'}
for arm, label in [('main', 'Lower weight'), ('both', 'Higher weight'),
                   ('scaled', 'Scaled lower'), ('coarse', 'Coarse solver')]:
    values = [drift[arm, 'ice'], errors[arm][3], drift[arm, 'rough'], drift[arm, 'normal']]
    assert '| ' + label + ' | ' + ' | '.join(f'{v:.8f}' for v in values) + ' |' in paper
for j in (3, 8):
    assert errors['main'][j] < errors['both'][j] < errors['scaled'][j]
assert all(errors['coarse'][3] < errors[a][3] for a in
           ('endpoint', 'history', 'schedule', 'main', 'both', 'scaled'))
assert f'{errors["coarse"][5]:.8f}' in paper

# Control failures and rounded drift changes in the abstract.
failed = {r[1]: set(r[2:]) for r in weather if r[0] == 'failed_against'}
assert set(failed) == {'main', 'scaled', 'coarse'}
assert all({'normal_order','rough_drift','normal_drift'} <= f for f in failed.values())
assert weather[-1] == 'interaction rule fail coarse rule fail'.split()
abstract = paper.split('## Abstract')[1].split('## 1.')[0]
assert 'each of two histories from its own reference state' in abstract
assert 'uncorrected solver had smaller thickness contrast error than every fitted correction' in abstract
for name, sign in [('ice', -1), ('rough', 1), ('normal', 1)]:
    change = 100*(drift['both',name]/drift['main',name] - 1)
    assert change*sign > 0 and f'{abs(change):.1f}%' in abstract
assert 'against all three controls' in paper

assert 'counts coarse 0 0 0 0 0 0'.split() in weather
assert 'both one clear near 84 17 63 120'.split() in weather
assert 'in 84 pairs, for one in 17 and for neither in 63' in paper
for arm, number in [('main', 57), ('both', 67)]:
    assert ['counts', arm, '0', '0', '0', '0', str(number), '0'] in weather
for j in (5, 7):
    assert f'from {errors["main"][j]:.8f} to {errors["both"][j]:.8f}' in paper
assert 'interaction rule fail coarse rule fail'.split() in weather
assert 'mean ‖C_early − C★‖' in paper
assert 'mean ‖C_late − C★‖' in paper
for arm in ('main', 'both', 'scaled', 'coarse'):
    split = [list(map(float, r[3:])) for r in weather
             if r[:2] == ['errors', arm] and r[2] in ('early', 'late')]
    assert len(split) == 2
    for j in (3, 5, 7, 8):
        assert abs((split[0][j] + split[1][j])/2 - errors[arm][j]) < 1.1e-11

stages = {r[2]: tuple(map(float, r[3:5])) for r in rows('penalties/stages.txt')
          if r[:2] == ['rms', 'all']}
for label in ('rime', 'continuous_input'):
    a, b = stages[label]
    assert a < b and f'from {a:.6f} to {b:.6f}' in paper
for label in ('ice', 'byte_rough', 'byte_normal', 'continuous_rough', 'continuous_normal'):
    a, b = stages[label]
    assert (b < a) == (label == 'ice')
    assert f'{abs(100*(b/a-1)):.1f}%' in paper

influence = rows('penalties/influence.txt')
assert 'pairs ice 67 53 44'.split() in influence
assert 'fell in 67 pairs, tied in 53 and rose in 44' in paper
assert 'Only 12 pairs' in paper and 'tied in 47' in paper
assert 'fell in 28 and rose in 26' in paper
for precision, signs, count in [('byte', 'L H H', 12), ('byte', 'L T T', 47),
                                ('continuous', 'L L L', 28), ('continuous', 'L H H', 26)]:
    assert f'joint {precision} {signs} {count}'.split() in influence
    assert str(count) in paper


def direction(x):
    return 'H' if x > 1e-9 else 'L' if x < -1e-9 else 'T'


deletions = rows('deletion/scores.txt')[1:]
for col in (6, 9):
    by_pair = {(int(r[0]), r[2]): direction(float(r[col+1])-float(r[col])) for r in deletions}
    assert all(by_pair[i, 'ice'] == 'L' for i in range(164))
    changed = {i for i in range(164) if any(by_pair[i, c] == 'L'
               for c in ('byte_rough', 'byte_normal'))}
    assert len(changed) == (0 if col == 6 else 38)
    if col == 6:
        for c in ('continuous_rough', 'continuous_normal'):
            assert [i for i in range(164) if by_pair[i, c] == 'L'] == [30]
assert '38 of 164' in paper

folds = {(int(r[0]), r[2]): direction(float(r[4])-float(r[3]))
         for r in rows('fold-choice/scores.txt')[1:]}
signs = Counter(''.join(folds[i, c] for c in ('ice', 'byte_rough', 'byte_normal'))
                for i in range(1, 33))
assert signs == {'LHH': 18, 'LLL': 14}
assert 'rose in 18 and fell in 14' in paper

witnesses = [r for r in rows('spill/hinge.txt') if r[:3] == ['all', 'continuous', 'increasing_slope']
             and r[3] in ('min', 'max')]
assert len(witnesses) == 2
for r in witnesses:
    t, a, b, lower, higher, gap = map(float, r[6:])
    assert (a, b) == (0.18, 0.66)
    assert (higher > lower) == (r[3] == 'max')
    assert f'| {t:.6f} | {lower*1e6:.2f} | {higher*1e6:.2f} |' in paper
schedule = rows('article/schedule.txt')
for control in ('main','coarse'):
    pairs = [(int(r[2]),int(r[3])) for r in schedule if r[0]==control and r[1]!='joint']
    assert len(pairs)==4
    if control=='main':
        # Differences in 1e-11 ticks. Require improvement beyond 100 ticks.
        assert sum(a+b < -200 for a,b in pairs)==1
        assert all(93*a+7*b < -10000 for a,b in pairs)
    else:
        assert all(min(a,b)>100 for a,b in pairs)
assert 'At 93% early updates it won all four' in paper
assert 'every response at every mixture' in paper
# The separate contact comparison uses one replay and two fixed site sets.
film = rows('contact/results.txt')
counts = {int(r[0]): int(r[4]) for r in film[2:11]}
assert (counts[8], counts[10]) == (119, 56)
assert f'fell from {counts[8]} to {counts[10]}' in paper
methods = {'neural', 'table', 'frozen', 'base', 'omitted'}
fields = {'roughness', 'normal'}
values = {}
for line in (root / 'contact/CohortResults.md').read_text().splitlines():
    cells = [item.strip() for item in line.split('|')[1:-1]]
    if len(cells) == 7 and cells[0] in methods:
        key = tuple(cells[:2])
        assert key not in values
        values[key] = tuple(float(cells[j]) for j in (2, 3, 5))
assert set(values) == {(m, f) for m in methods for f in fields}
assert sum(change > 1e-12 and max(a, b) < -1e-12
           for change, b, a in values.values()) == 7
assert 'seven of ten comparisons across five methods and two material channels' in paper
assert 'All ten comparisons share one replay' in paper

# Predicted coverage changes the material input while retaining all sites.
coverage = rows('coverage/results.txt')
changes = {r[1]: int(r[-1]) for r in coverage if r[0] == 'counts'}
histories = 2 * int(weather[0][1])
assert (changes['main'], histories, changes['both']) == (27, 328, 32)
assert '27 of 328 histories at the lower weight and 32 at the higher weight' in paper
scores = {(r[1], r[3]): tuple(map(float, r[5:])) for r in coverage
          if r[0] == 'score' and r[2] == 'neural' and r[4] == 'predicted'}
for channel, name in [('rough', 'roughness'), ('normal', 'normal')]:
    drift_lo, contrast_lo, endpoint_lo = scores['main', channel]
    drift_hi, contrast_hi, endpoint_hi = scores['both', channel]
    assert drift_hi > drift_lo > 0
    assert f'{name} drift by {100*(drift_hi/drift_lo-1):.2f}%' in paper
    if channel == 'rough':
        assert contrast_hi < contrast_lo
    else:
        assert contrast_hi > contrast_lo
    assert endpoint_hi > endpoint_lo
assert 'roughness contrast fell while error in the normal contrast rose' in paper
assert 'Both endpoint errors rose.' in paper
print('PASS short paper tables, stages, deletions, folds and bends')
