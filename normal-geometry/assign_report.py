"""Render all registered light counts with outward rounding in squared lamp units."""
from fractions import Fraction as F
from pathlib import Path
from assign_check import unpack

HERE = Path(__file__).resolve().parent


def format_gap(x,lower):
    # Six places after rescaling by 10^12. Round away from the interval.
    units = x*10**18
    z = units//1 if lower else -(-units//1)
    out = ('−' if z<0 else '')+f'{abs(z)//10**6}.{abs(z)%10**6:06d}'
    if lower:
        assert F(out.replace('−','-'))/10**12<=x
    else:
        assert F(out.replace('−','-'))/10**12>=x
    return out


def format_mask(mask):
    return '—' if mask is None else f'`{mask:04x}`'


def block(frost,group,rows):
    title = ('Eight-bit frost' if frost=='byte' else 'Continuous frost')
    label = ('all 164 pairs' if group=='all' else 'pair 30 omitted')
    out = [f'### {title}, {label}', '',
           '| Y sites | Assignments | Lower | Upper | Decision | Positive mask | Negative mask |',
           '|---:|---:|---:|---:|---|---|---|']
    for k,n,a,b,pos,neg,status in rows:
        out.append(f'| {k} | {n:,} | {format_gap(a,True)} | {format_gap(b,False)} | {status} | {format_mask(pos)} | {format_mask(neg)} |')
    return '\n'.join(out)


def build(data):
    return '\n\n'.join(block(f,g,rows) for (f,g),rows in data.items())


if __name__=='__main__':
    print(build(unpack((HERE/'assign.txt').read_text())))
