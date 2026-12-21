"""Check the table and the mechanism using the archived and original inputs."""
from contextlib import redirect_stdout
from io import StringIO
from pair_decisions import HERE, parse, signs, PRIMARY
from pair_example import verify
from trace import inputs
from normal_pair import encode, CODECS
import numpy as np


def check(text):
    data = parse((HERE/'pair_scores.txt').read_text().splitlines())
    assert len(data) == 810 and all(v is not None for v in data.values())
    cases = {k[:-1] for k in data}
    assert len(cases) == 162
    tags = [signs(data, k, 'Arc', 'Linear') for k in cases]
    assert tags.count('TT') == 90 and tags.count('WL') == 72
    for k in cases:
        expected = 'WL' if k[0] in (3, 7, 8, 10) else 'TT'
        assert signs(data, k, 'Arc', 'Linear') == expected
    for t in (8,12):
        key = (t,*PRIMARY[1:])
        for name in ('Separate','Coupled','Chart','Linear','Arc'):
            cells = ' | '.join(f'{x*1000:.8f}' for x in data[key+(name,)][:3])
            assert text.count(f'| {t} | {name} | {cells} |') == 1
        assert signs(data,key,'Chart','Separate') == 'WW'
        if t == 8:
            assert signs(data,key,'Coupled','Separate') == 'WW'
            x, y = [data[key+(mode,)] for mode in ('Linear','Chart')]
            assert x[2] > y[2] and f'{100*(1-x[1]/y[1]):.1f}%' in text
            assert max(abs(x[i]-data[key+('Arc',)][i]) for i in (0,1)) < 4e-8
    for fragment in ('failed its primary test','90 tied','other 72','No reconstruction was invalid'):
        assert fragment in text
    output = StringIO()
    with redirect_stdout(output):
        verify()
    for line in output.getvalue().splitlines()[1:]:
        assert '| '+' | '.join(line.split())+' |' in text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    text = (HERE/'PairResults.md').read_text()
    check(text)
    for bad in ('49.5%', '5.794157','90 tied','other 72','1.52870340'):
        try:
            check(text.replace(bad, '?'))
        except AssertionError:
            continue
        raise AssertionError(bad)
    seen = 0
    for t, material, source in inputs():
        if t != 12:
            continue
        assert np.all(source[0] == [0.,0.,1.])
        for code in CODECS:
            for inc in (False,True):
                first = encode(source,'Linear',code,inc)
                assert first == encode(source,'Arc',code,inc)
                assert first[:238] == first[238:]
                seen += 1
    assert seen == 18
    print('PASS both tables, 162 outcomes, 18 matched payloads and five rejected edits')
