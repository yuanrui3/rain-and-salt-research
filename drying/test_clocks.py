"""Exercise the optional metadata parser without contacting any data provider."""
from datetime import datetime, timedelta
from clocks import times, read_geometry, inspect

base = datetime(2000, 2, 29, 23, 12)
offsets = [i*300+i//3 for i in range(30)]
info = b'header\r\n' + b''.join(
    f'\t{i+1:02} : {base+timedelta(seconds=t):%m/%d/%Y %H:%M:%S}\r\n'.encode('ascii')
    for i, t in enumerate(offsets))
assert times(info) == offsets
lines = [b'Exposure 1 3 6', b'F ignored', b'L 0 0 1', b'V 0 0 1']
assert read_geometry(iter(lines)) == ((1., 3., 6.), (0., 0., 1.), ((0., 0., 1.),))
for func, value in [(times, info.replace(b'02 :', b'01 :')),
                    (times, info.replace(b'/2000 ', b'/00 ')),
                    (read_geometry, iter(lines[:2]+lines[3:])),
                    (read_geometry, iter(lines+lines[1:3]+[b'V 1 0 0'])),
                    (inspect, b'wrong file')]:
    try:
        func(value)
    except ValueError:
        continue
    raise AssertionError('accepted malformed input')
print('PASS clock rollover, four-digit dates, direction markers and digest guard')
