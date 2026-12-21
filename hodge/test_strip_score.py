"""Invented cases at the positioning cutoff and the mode crossover."""
from test_strip_record import original
from strip_score import measure
from strip_table import check


def result(indices):
    values = [7]*412
    for j in indices:
        values[j] = 1
    return measure('Direct', original(values, 208))


def main():
    assert result([])[7:] == ('Rank', 11, 15, 'no')
    assert result(range(412))[7:] == ('Raw', 215, 219, 'no')
    tied = result(range(65))
    assert tied[5:] == (75, 75, 'Strip', 75, 79, 'no')
    assert result(range(66))[5:] == (75, 76, 'Strip', 75, 79, 'yes')
    # Same occupied counts per block. Half the entries of each block
    # in consecutive positions versus every second position.
    close = result(list(range(104))+list(range(208, 310)))
    apart = result(range(0, 412, 2))
    assert close[0] == apart[0] == 206 and close[2] == apart[2]
    assert close[7:] == ('Strip', 145, 149, 'yes')
    assert apart[7:] == ('Mask', 164, 168, 'no')
    line = '12 analytic out Direct nonzero 66 66 141.749496 215 94 75 76 Strip 75 79 yes 66'
    check(line)
    for index, bad in enumerate(('zero', '65', '67', '141.749497', '214', '95',
                                 '74', '77', 'Mask', '76', '80', 'no', '64'), start=4):
        parts = line.split()
        parts[index] = bad
        try:
            check(' '.join(parts))
        except AssertionError:
            continue
        raise AssertionError((index, bad))
    print('PASS mode selection, tie rule, indexing and matched occupancy')


if __name__ == '__main__':
    main()
