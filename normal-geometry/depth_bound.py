"""Sufficient depth and scalar integer replay of twelve-response site scores."""
from math import sqrt
from pathlib import Path
from native_depth import observations, score, rms, drift, sign


def rows(field):
    def project(v):
        x,y,z = v
        return [(z+x)/sqrt(2),(z-x/2+y*sqrt(.75))/sqrt(2),(z-x/2-y*sqrt(.75))/sqrt(2)]
    return [tuple(zip(*(project(v) for v in cell))) for row in field.tolist() for cell in zip(*row)]


def replay(data,bits):
    n = 2**bits-1
    accum = 0
    for cell in data:
        p,q,r = [round(a*n)-round(b*n)-round(c*n)+round(d*n) for a,b,c,d in cell]
        accum += 12*(p*p+q*q+r*r)-2*(p+q+r)**2
    assert len(data)==2624 and accum>=0
    return sqrt(accum/(9*2624*n*n))


def main():
    fields = list(observations())
    ref = min(rms(drift(a)) for arm,name,a,b in fields)
    sufficient = next(k for k in range(1,64) if 4/(2**k-1)<=.1*ref)
    print('first sufficient',sufficient)
    print('bits (ratio vector_error)x4 gap_byte gap_continuous signs rms_pass vector_pass bound_ratio')
    data = {(arm,name):rows(b) for arm,name,a,b in fields}
    old = Path(__file__).with_name('native-depth.txt').read_text().splitlines()
    for bits in range(8,21):
        measured = {k:replay(v,bits) for k,v in data.items()}
        gaps = [measured['both',f]-measured['main',f] for f in ('byte','continuous')]
        signs = ''.join(sign(g) for g in gaps)
        if bits<=16:
            row = old[bits-5].split()
            assert row[0]==str(bits) and row[9:12]==[*(f'{g:.11f}' for g in gaps),signs]
            continue
        values = []
        for arm,name,a,b in fields:
            pair,obs = score(a,b,bits)
            assert abs(obs-measured[arm,name])<=1e-12
            assert pair[1]*rms(drift(a)) <= 4/(2**bits-1)
            values.extend(pair)
        print(bits,*(f'{v:.6f}' for v in values),*(f'{g:.11f}' for g in gaps),signs,
              all(abs(t-1)<=.1 for t in values[::2]),max(values[1::2])<=.1,
              f'{4/(2**bits-1)/ref:.6f}')


if __name__=='__main__':
    main()
