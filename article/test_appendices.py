"""Check manuscript claims about mask attenuation, flag pairing and mean error."""
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def row(data, *key):
    found = [s for s in data if s[:len(key)] == list(key)]
    require(len(found) == 1, str(key))
    return found[0]


def audit(article, masks, flags, losses):
    def claim(part, phrase):
        where = article.split('## ' + part + '. ')[1].split('\n## ')[0]
        require(where.count(phrase) == 1, 'claim ' + phrase)

    for material in ('reference', 'neural'):
        covered = row(masks, '20', '10s', material)
        opened = row(masks, '20', 'open', material)
        require(0 < D(covered[3]) == D(covered[4]) < 1 and D(opened[3]) == D(opened[4]) == 1,
                'coverage weights')
        claim('A', f'was only {D(covered[3]):.6f}.')
        require(D(covered[6]) > D(covered[5]) and D(opened[6]) > D(covered[6]), 'attenuation')
        claim('A', f'about {D(covered[6])*10**7:.0f} × 10⁻⁷ RMS roughness drift with either material')
        claim('A', f'Opening the mask raised that to {D(opened[6]):.5f}.')

    for fit in ('original', 'svd'):
        n = row(flags, '2', fit, 'normal')
        r = row(flags, '2', fit, 'roughness')
        count, rem = divmod(sum(map(int, n[4:7])), int(n[3]))
        require(rem == 0 and n[7] == n[11], 'night count')
        claim('C', f'{n[7]} of the {count} nights')
        require(D(n[13]) < D(n[14]) and D(n[13]) > 0, 'mixed width')
        reduction = 100 * (1 - D(n[13])/D(n[14]))
        claim('C', f'by only {reduction:.5f}% relative')
        require(D(r[13]) == D(r[14]), 'roughness reduction')
        claim('C', 'For roughness there was no reduction.')

    low = row(losses, 'neural.any.low')
    require(low[5:] == ['neural', '0', '0'] and all(F(x) < 0 for x in low[1:5]), 'joint wins')
    claim('D', 'zero probability of a simultaneous neural win')
    claim('D', 'the network had smaller expected squared error')
    independent = row(losses, 'independent')
    for name, value in zip(('rough8', 'normal8', 'rough12', 'normal12'),
                           independent[1:5], strict=True):
        bound = row(losses, name)
        require(F(value) < 0 and 0 <= F(bound[4]) < (F(24, 100) * F(value))**2,
                'radius ' + name)
    claim('D', 'less than 24% of its independent magnitude')
    claim('D', 'No mean could reverse or tie.')


def run():
    def rows(path):
        return [s.split() for s in (ROOT/path).read_text().splitlines()]

    article = (ROOT/'Appendices.md').read_text()
    # Group the mask records by depth, gate and material for unique lookup.
    masks = [s[:2] + [s[4]] + s[2:4] + s[5:] for s in rows('reachable/transmission.txt')]
    flags = rows('flag-reliability/spatial.txt')
    losses = rows('registration-law/expected.txt')
    audit(article, masks, flags, losses)
    for old, new in (('0.000443', '0.00443'), ('0.00158', '0.00157'),
                     ('7 × 10⁻⁷', '7 × 10⁻⁶'), ('85 of the 512', '85 of the 513'),
                     ('0.00374%', '0.0374%'), ('no reduction.', 'a reduction.'),
                     ('zero probability', 'unit probability'), ('less than 24%', 'less than 23%'),
                     ('smaller expected squared error', 'larger expected squared error'),
                     ('No mean could', 'One mean could')):
        try:
            audit(article.replace(old, new), masks, flags, losses)
        except ValueError as err:
            if not str(err).startswith('claim '):
                raise
        else:
            raise AssertionError(old)
    edits = [
        (masks, ('20', '10s', 'reference'), 4, '0', 'coverage weights'),
        (masks, ('20', '10s', 'neural'), 6, '0', 'attenuation'),
        (flags, ('2', 'original', 'normal'), 7, '0', 'night count'),
        (flags, ('2', 'svd', 'normal'), 14, '0', 'mixed width'),
        (flags, ('2', 'original', 'roughness'), 13, '0', 'roughness reduction'),
        (losses, ('neural.any.low',), 7, '1', 'joint wins'),
        (losses, ('neural.any.low',), 3, '0', 'joint wins'),
        (losses, ('independent',), 4, '0', 'radius normal12'),
        (losses, ('rough8',), 4, '1', 'radius rough8'),
    ]
    for table, key, column, value, message in edits:
        record = row(table, *key)
        original, record[column] = record[column], value
        try:
            audit(article, masks, flags, losses)
        except ValueError as err:
            if str(err) != message:
                raise
        else:
            raise AssertionError(message)
        finally:
            record[column] = original
    audit(article, masks, flags, losses)
    print('PASS three appendix comparisons, ten rejected edits and nine rejected records')


if __name__ == '__main__':
    run()
