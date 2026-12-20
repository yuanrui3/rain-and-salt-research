"""Read an attributed projection of the source table after checking identity."""
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from fractions import Fraction

DIGEST = 'ca62b37cc0c7549fdf966382cffac7b0fd701ee9b6d8cbf04f806da96dd1f42f'
HEADER = ['index','datetime','soil_moisture','soil_temperature',*map(str,range(454,951,4))]
COLUMNS = ['index','soil_moisture','soil_temperature','470','550','650']


def numeric(text):
    value = Decimal(text)
    if not value.is_finite():
        raise ValueError('nonfinite number')
    return Fraction(value)


def project(text, size):
    reader = csv.reader(StringIO(text), strict=True)
    if next(reader) != HEADER:
        raise ValueError('header')
    seen = set()
    table = []
    for row in reader:
        if len(row) != len(HEADER) or any(not s.strip() for s in row):
            raise ValueError('missing entry')
        values = dict(zip(HEADER,row,strict=True))
        numbers = [numeric(values[k]) for k in HEADER if k != 'datetime']
        if numbers[0] in seen:
            raise ValueError('duplicate index')
        seen.add(numbers[0])
        cols = [values[k] for k in COLUMNS]
        if min(map(numeric,cols[3:])) <= 0:
            raise ValueError('nonpositive band')
        table.append(cols)
    if len(table) != size:
        raise ValueError('record count')
    return table


def extract(data):
    if len(data) != 1696782 or sha256(data).hexdigest() != DIGEST:
        raise ValueError('source identity')
    return project(data.decode('utf8'),679)


def synthetic():
    first = ['1','invented','4.0','-2.0',*map(str,range(1,126))]
    second = ['2', *first[1:]]
    def encode(*rows):
        return ''.join(','.join(r)+'\n' for r in rows)
    good = encode(HEADER,first,second)
    assert project(good,2)[0] == ['1','4.0','-2.0','5','25','50']
    for bad, msg in ((good.replace('454,','456,'),'header'),
                     (good.replace('2,invented','1.0,invented'),'duplicate index'),
                     (good.replace('-2.0,',','),'missing entry'),
                     (good.replace('-2.0,','NaN,'),'nonfinite number'),
                     (good.replace(',25,',',0,'),'nonpositive band'),
                     (encode(HEADER,first),'record count')):
        try:
            project(bad,2)
        except ValueError as e:
            assert str(e) == msg
        else:
            raise AssertionError(msg)
    print('PASS invented indices, band locations and six reader faults')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    synthetic()
