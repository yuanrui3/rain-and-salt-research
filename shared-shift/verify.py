"""Verify a published area report by completing wildcards in each occupied bin."""
from collections import Counter
from itertools import product
from pathlib import Path


ROWS = {'both_times':('Both times and channels','1111'),
        'both_8s':('Both channels at 8 s','1100'),
        'both_12s':('Both channels at 12 s','0011'),
        'rough_8s':('Roughness at 8 s','1000'),
        'normal_8s':('Normal at 8 s','0100'),
        'rough_12s':('Roughness at 12 s','0010'),
        'normal_12s':('Normal at 12 s','0001')}


def check(text):
    lines = text.splitlines()
    tag, origin = lines[0].split()
    assert tag == 'origin' and len(origin)==4 and set(origin)<=set('+-0')
    assert lines[1] == 'depth partial_pattern cells'
    cut = lines.index('depth projection pattern low high total tied unresolved decision')
    bins = {8:{},12:{}}
    for line in lines[2:cut]:
        d, code, weight = line.split()
        assert code not in bins[int(d)] and len(code)==4 and int(weight)>0
        assert set(code) <= set('+-0?')
        bins[int(d)][code] = int(weight)
    records = {}
    for d,partial in bins.items():
        total = 4*(1<<d)**2
        assert sum(partial.values()) == total
        for name,(_,mask) in ROWS.items():
            lower,upper = Counter(),Counter()
            tied = unresolved = 0
            for code,weight in partial.items():
                wanted = [v for v,m in zip(code,mask,strict=True) if m=='1']
                if '0' in wanted:
                    tied += weight
                    continue
                for filled in product(*(v if v!='?' else '+-' for v in wanted)):
                    upper[''.join(filled)] += weight
                if '?' in wanted:
                    unresolved += weight
                else:
                    lower[''.join(wanted)] += weight
            assert sum(lower.values())+tied+unresolved == total
            for signs in product('+-',repeat=mask.count('1')):
                key = ''.join(signs)
                lo,hi = lower[key],upper[key]
                decision = 'absent' if hi==0 else 'unresolved' if lo==0 else 'present'
                records[d,name,key] = lo,hi,total,tied,unresolved,decision
    seen = set()
    for line in lines[cut+1:]:
        d,name,key,lo,hi,total,tied,unknown,status = line.split()
        index = int(d),name,key
        assert index not in seen
        seen.add(index)
        assert records[index] == (int(lo),int(hi),int(total),int(tied),int(unknown),status)
    assert set(records)==seen and len(records)==64
    return origin,records


def percent(n):
    return f'{n//1000}.{n%1000:03d}%'


def table(records):
    lines = ['| Required wins | Network | Fitted table |', '|---|---:|---:|']
    for key,(label,mask) in ROWS.items():
        cells = []
        for s in '-+':
            lo, hi, total, *_, status = records[12,key,s*mask.count('1')]
            a = lo*100000//total
            b = (hi*100000+total-1)//total
            val = percent(a) if a == b else f'{percent(a)} to {percent(b)}'
            if status == 'unresolved':
                val += ' (unresolved)'
            cells.append(val)
        lines.append(f'| {label} | {cells[0]} | {cells[1]} |')
    return '\n'.join(lines)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    origin,records = check(Path(__file__).with_name('results.txt').read_text(encoding='ascii'))
    print(table(records))
