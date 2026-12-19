"""Hand-solvable edge cases for interval and tie handling."""
from fractions import Fraction as F
from table import intervals, winners, TIE, require


def run():
    # A line that only touches the minimum at one weight, a duplicate,
    # and a strictly dominated line.
    lines = {'up': (0, 2), 'down': (2, 0), 'flat': (1, 1),
             'copy': (0, 2), 'high': (2, 2)}
    lines = {k: tuple(map(F, pair)) for k, pair in lines.items()}
    h = F(1, 2)
    exact = intervals(lines, F(0))
    require(exact == {'up': (0, h), 'down': (h, 1), 'flat': (h, h),
                      'copy': (0, h)}, 'point and identical lines')
    near = intervals(lines, TIE)
    require(near['flat'] == (h-TIE/2, h+TIE/2), 'band')
    require(near['up'] == near['copy'] == (0, h+TIE/4), 'crossing')
    require(near['down'] == (h-TIE/4, 1) and 'high' not in near, 'dominated')
    require(winners(lines, h, TIE) == ('up', 'down', 'flat', 'copy'), 'four-way tie')

    lines = {'a': (F(0), F(0)), 'b': (F(0), F(1)),
             'c': (F(1), F(0)), 'd': (TIE, TIE)}
    require(intervals(lines, F(0)) == {'a': (0, 1), 'b': (0, 0), 'c': (1, 1)},
            'endpoint ties')
    require(intervals(lines, TIE) == {'a': (0, 1), 'b': (0, TIE),
                                    'c': (1-TIE, 1), 'd': (0, 1)}, 'inclusive tolerance')
    print('PASS crossing, point, parallel, duplicate, dominated and endpoint checks')


if __name__ == '__main__':
    run()
