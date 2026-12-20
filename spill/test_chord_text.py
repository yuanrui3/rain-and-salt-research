"""Check displayed decisions, including ties that disappear under rounding."""
from audit_chord import audit,HERE


def check(text,rows):
    cells = [[v.strip() for v in line.split('|')[1:-1]] for line in text.splitlines()
             if line.startswith(('| absolute |','| centered |'))]
    assert len(cells)==16
    totals = {}
    for shown,raw in zip(cells,rows[1:],strict=True):
        data = raw.split()
        assert shown[:3]==data[:3]
        assert shown[3:]==[format(float(v),'.6f') for v in data[3:8]]
        method,d,channel = data[:3]
        win,tie,product,geometry = map(int,data[8:])
        assert win+tie==1 and product==1 and geometry==int(channel=='normal')
        if channel=='normal':
            assert float(data[4])<float(data[6])
        k = method,channel
        totals[k] = totals.get(k,0)+win
        if k==('centered','normal') and d=='1/2':
            for i in (3,4,5,7):
                assert shown[i] in text.split('## What changed')[0]
    assert totals=={('absolute','roughness'):3,('absolute','normal'):4,
                    ('centered','roughness'):4,('centered','normal'):4}
    for phrase in ('lowered all 16','lowered all eight normal bounds',
                   'three strict improvements and one tie','four strict improvements',
                   'Both estimates beat the chord ceiling in all four cases'):
        assert phrase in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE/'ChordResults.md').read_text()
    rows = (HERE/'chord.txt').read_text().splitlines()
    audit(rows)
    check(text,rows)
    for phrase in ('0.312098','one tie','| 0.660000 |','lowered all 16'):
        try:
            check(text.replace(phrase,'?'),rows)
        except AssertionError:
            continue
        raise AssertionError('unchecked prose edit')
    for i,j in ((1,3),(2,4),(7,9),(10,11),(16,7)):
        altered = rows.copy()
        data = altered[i].split()
        data[j] = '9'
        altered[i] = ' '.join(data)
        try:
            audit(altered)
        except AssertionError:
            continue
        raise AssertionError('unchecked numerical edit')
    print('16 chord rows, counts, four altered claims and five altered records checked')
