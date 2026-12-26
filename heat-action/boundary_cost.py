"""Post hoc payload accounting using only the number of interior splits."""
from math import comb
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]/'ordered-save'))
from ordered import shape,encode,decode,independent


def cost(records,width=32):
    if type(width)!=int or not 2<=width<=32 or type(records)!=int or not 2<=records<=min(45247,2**width-1):
        raise ValueError('Expected at least two records and distinct interior splits')
    count = records-1
    columns = 2**width-2
    possibilities = comb(columns,count)
    minimum = (possibilities-1).bit_length()
    low,bits,size = shape(count,width)
    assert minimum<=bits
    return low,(minimum+7)//8,size,(count*width+7)//8


def report(text):
    rows = ['| Condition | Records | Raw bytes | Packed bytes | General lower bound (bytes) | Low bits |',
            '| --- | ---: | ---: | ---: | ---: | ---: |']
    for line in text.splitlines():
        if not line.startswith(('| original |','| separate |','| paired |')):
            continue
        name,r,b = [x.strip() for x in line.split('|')[1:4]]
        n = int(r.replace(',',''))
        low,bound,size,raw = cost(n)
        assert b==f'{raw:,}'
        rows.append(f'| {name} | {n:,} | {raw:,} | {size:,} | {bound:,} | {low} |')
    assert len(rows)==5
    return '\n'.join(rows)
