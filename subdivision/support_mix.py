"""Audit the printed support-group means. No model fitting or sample access."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re

SCALE = 10**9
METHODS = ('target','step60','limit','coarse','learned')
FIELDS = ('roughness','normal')


def interval(s):
    if not re.fullmatch(r'[0-9]+\.[0-9]{9}',s):
        raise ValueError('expected a nonnegative nine-place decimal')
    value = F(s)
    unit = F(1,2*SCALE)
    return max(F(0),value-unit),value+unit


def intersect(full,parts,weights,n):
    lo,hi = interval(full)
    for count,mean in zip(weights,parts,strict=True):
        if (count==0)!=(mean=='NA'):
            raise ValueError('missingness disagrees with denominator')
    implied = tuple(sum(count*interval(mean)[i] for count,mean in zip(weights,parts)
                        if count)/n for i in (0,1))
    if max(lo,implied[0])>min(hi,implied[1]):
        raise ValueError('inconsistent pooled error')


def load(text):
    lines = text.splitlines()
    tables = {}
    for stage,counts in [('common',(280,42,190)),('washout',(0,0,512))]:
        start, = [i for i,r in enumerate(lines) if r.startswith(stage+' pairs ')]
        header = lines[start].split()
        assert header[1::2]==['pairs','near-ties','shared','one','clear']
        assert int(header[2])==sum(counts)==512 and tuple(map(int,header[6::2]))==counts
        first = lines.index('method calls channel order_error_all shared one',start)+1
        end = lines.index('method changed_frost_bytes changed_under_closed_gate',first)
        data = {}
        for row in lines[first:end]:
            method,calls,field,total,both,one = row.split()
            key = method,calls,field
            assert key not in data
            intersect(total,(both,one),counts[:2],512)
            if stage=='washout':
                assert F(total)==0
            data[key] = total,both,one
        assert set(data)==set(product(METHODS,('1','8'),FIELDS))
        tables[stage] = data
    return tables['common']


def gap(a,b):
    al,ah = interval(a)
    bl,bh = interval(b)
    return al-bh,ah-bl


def bounds(data,calls,field):
    parts = [gap(a,b) for a,b in zip(data['learned',calls,field][1:],
                                      data['coarse',calls,field][1:],strict=True)]
    lo,hi = min(x for x,y in parts),max(y for x,y in parts)
    label = 'lower' if hi<0 else 'higher' if lo>0 else 'open'
    names = ('both','one')
    limiting = [name for name,(x,y) in zip(names,parts)
                if (y==hi if label=='lower' else x==lo if label=='higher' else True)]
    return lo,hi,label,','.join(limiting)


def report(text):
    data = load(text)
    for calls,field in product(('1','8'),FIELDS):
        lo,hi,label,limiting = bounds(data,calls,field)
        assert (lo*SCALE).denominator==(hi*SCALE).denominator==1
        yield f'| {calls} | {field} | {lo*SCALE} | {hi*SCALE} | {label} | {limiting} |'


if __name__=='__main__':
    print(*report(Path(__file__).with_name('results.txt').read_text()),sep=chr(10))
