"""Independent decimal replay with a three-direction quadrature."""
from pathlib import Path
import numpy as np
from predicted_replay_score import inputs
from state_replay_audit import reconstruct,independently


def audit():
    from score import alt
    expected = {}
    for path,arm,q,j,g,reference,cont,byte in inputs():
        t = np.clip(-q[...,0]/1.25,0,1)
        source = np.floor(255*(t*t*(3-2*t))+.5)
        np.testing.assert_array_equal(source,j)
        ratio = np.clip((source/255.-.04)/.90,0,1)
        gate = ratio*ratio*(3-2*ratio)
        np.testing.assert_allclose(gate,g,rtol=0,atol=1e-12)
        for frost,f in [('byte',byte),('continuous',cont)]:
            original = alt.S.material(f,gate,'neural')
            for fmt in ('G8','J8','J16'):
                x,y = reconstruct(f,gate,source,fmt)
                replay = alt.S.material(x,y,'neural')
                for group,ids in [('all',np.arange(164)),('omit30',np.delete(np.arange(164),30))]:
                    for channel,rms in zip(('normal','roughness'),independently(original[ids],replay[ids]),strict=True):
                        expected[path,group,frost,fmt,channel,arm] = rms
    assert len(expected)==96
    scored,decisions = set(),set()
    for line in Path(__file__).with_name('PredictedReplayResults.md').read_text().splitlines():
        if line.startswith('## '):
            name = line.split()[1]
        if not line.startswith(('| all |','| omit30 |')):
            continue
        fields = [s.strip() for s in line.split('|')[1:-1]]
        key = (name,*fields[:4])
        if len(fields)==8:
            full = key+(fields[4],)
            np.testing.assert_allclose(list(map(float,fields[5:])),expected[full],rtol=0,atol=5.1e-7)
            scored.add(full)
        else:
            low,high = [expected[key+(arm,)] for arm in ('main','both')]
            gaps = [high[k]-low[k] for k in (0,1)]
            np.testing.assert_allclose(list(map(float,fields[4:6])),gaps,rtol=0,atol=5.1e-7)
            assert fields[6:8]==['tie' if abs(x)<=1e-4 else 'increase' if x>0 else 'decrease' for x in gaps]
            assert fields[8:]==['yes' if a[0]-a[2]>1e-6 else 'no' for a in (low,high)]
            decisions.add(key)
    assert scored==set(expected) and len(decisions)==48
    print('Verified predicted coverage, 96 RMS triplets and 48 decisions by decimal and ring replay.')


if __name__=='__main__':
    audit()
