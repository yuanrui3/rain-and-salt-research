"""Check the printed transitions using separate coverage and shading routines."""
from pathlib import Path
from collections import Counter
import numpy as np
import measure
from independent import inputs, shader


def audit():
    ref, states = measure.get_inputs()
    reference = inputs(ref)[2]
    text = Path(__file__).with_name('PairResults.md').read_text()
    labels = ['Better', 'Tie', 'Worse']
    for mode in ('neural','analytic'):
        block = text.split('## ' + mode.capitalize() + ' material')[1].split('## ')[0]
        data = {}
        for arm in ('main','both'):
            _, frost, predicted = inputs(states[arm])
            for j, gate in enumerate((reference, predicted)):
                a,b,c,d = shader(frost/255,gate,mode).transpose(1,0,2,3)
                change = (c-a) - (d-b)
                for field, col in [('rough',slice(3,4)),('normal',slice(0,3))]:
                    data[arm,j,field] = np.linalg.norm(change[...,col],axis=(1,2))/4
        reverse = {}
        for field in ('rough','normal'):
            delta = np.array([data['both',j,field] - data['main',j,field] for j in (0,1)])
            codes = np.where(delta < -1e-9, 0, np.where(delta > 1e-9, 2, 1))
            counts = Counter(map(tuple,codes.T))
            for i, label in enumerate(labels):
                line = '| ' + ' | '.join([field,label] + [str(counts[i,j]) for j in range(3)]) + ' |'
                assert block.splitlines().count(line) == 1
            reverse[field] = set(np.flatnonzero(np.abs(codes[0]-codes[1]) == 2))
            if field == 'normal':
                normal_difference = delta[:,0]
            for k in sorted(reverse[field]):
                print(mode, field, 'zero-based pair', k, 'higher minus lower', *delta[:,k])
        r,n = reverse['rough'], reverse['normal']
        assert not r and n == {0}
        values = ' to '.join(f'{v*1e6:+.2f}' for v in normal_difference)
        assert values in Path(__file__).with_name('Results.md').read_text()
        assert f'**{len(r|n)} of 164 pairs**' in block
        assert f'Roughness reversed in {len(r)}, normals in {len(n)}, and both in {len(r&n)}.' in block


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    audit()
