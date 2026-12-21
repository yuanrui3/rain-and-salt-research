"""Conservative printed endpoints from the independently checked certificate archive."""
from fractions import Fraction as F
from local_verify import validate,HERE
from local_score import recover_controls


def endpoint(x,lower):
    t = x*10**21
    k = t//1 if lower else -(-t//1)
    val = ('−' if k<0 else '')+f'{abs(k)//10**9}.{abs(k)%10**9:09d}'
    u = F(val.replace('−','-'))/10**12
    assert 0<=(x-u if lower else u-x)<F(1,10**21)
    return val


def report(results):
    out = ['| Frost | Pairs | Minimum interval | Maximum interval | Decision |',
           '|---|---|---|---|---|']
    for (f,g),(a,b,c,d,decision) in results.items():
        name = 'Eight-bit' if f=='byte' else 'Continuous'
        group = 'All' if g=='all' else 'Omit 30'
        low = f'[{endpoint(a,True)}, {endpoint(b,False)}]'
        high = f'[{endpoint(c,True)}, {endpoint(d,False)}]'
        out.append(f'| {name} | {group} | {low} | {high} | {decision} |')
    return '\n'.join(out)


if __name__=='__main__':
    print(report(validate((HERE/'local.txt').read_text(),*recover_controls())))
