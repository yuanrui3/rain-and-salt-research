"""Join fixed-origin block scores to whole-patch controls at different byte costs."""
from decimal import Decimal as D
from block_table import HERE,MODES,GROUPS,CASES,parse


def joined(result,normal_rows,light_rows):
    nc,lc = {},{}
    for line in normal_rows[1:]:
        t,mat,spatial,edge,m,n,status,down,e,d,*rest = line.split()
        if (t,mat) in CASES and m in MODES and (spatial,edge)==('Split','out'):
            assert n=='476' and status=='ok' and down=='0'
            key = t,mat,m
            assert key not in nc
            nc[key] = D(e),D(d)
    for line in light_rows:
        tag,t,mat,m,*tail = line.split()
        if tag=='score' and m in MODES and tuple(tail[:2]) in GROUPS:
            key = (t,mat,m,*tail[:2])
            assert key not in lc
            lc[key] = tuple(map(D,tail[2:]))
    source,normal,light,_ = result
    assert set(source)==set(CASES)
    yield 'time material mode bytes channel endpoint response'
    for c in CASES:
        for m in MODES:
            key = (*c,m)
            ours = normal[c,m,(0,0)][:2]
            theirs = nc.pop(key)
            for size,values in ((476,theirs),(672,ours)):
                yield ' '.join(map(str,[*key,size,'normal',*values]))
            for k in GROUPS:
                base = lc.pop((*key,*k))
                measured = light[c,m,(0,0),k]
                assert abs(base[0]-measured[0])<=D('1e-12')
                for size,values in ((476,base),(672,measured)):
                    yield ' '.join(map(str,[*key,size,'_'.join(k),*values[1:]]))
    assert not nc and not lc


def primary(lines):
    header = ['| Representation | Bytes | Endpoint normal | Response normal | Centre plane | Centre outside | 5 mm plane | 5 mm outside |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    data = {}
    for row in lines[1:]:
        t,mat,mode,size,name,a,b = row.split()
        if (t,mat)==('8','analytic'):
            k = mode,size,name
            assert k not in data
            data[k] = D(a),D(b)
    for mode in MODES:
        for size in ('476','672'):
            values = list(data.pop((mode,size,'normal')))
            for k in GROUPS:
                values.append(data.pop((mode,size,'_'.join(k)))[1])
            header.append(f'| {mode} | {size} | '+' | '.join(f'{v*1000:.8f}' for v in values)+' |')
    assert not data
    return '\n'.join(header)


if __name__=='__main__':
    def read(name):
        return (HERE/name).read_text().splitlines()
    rows = list(joined(parse(read('block.txt')),read('pair_scores.txt'),read('pair_light.txt')))
    primary(rows)
    print(*rows,sep='\n')
