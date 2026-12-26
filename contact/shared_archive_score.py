"""Compare one common transfer with arbitrary independent site transfers."""
from math import prod
from pathlib import Path
import sys
from action_count import count
from shaded_score import quantize


def vector_count(rows,h):
    # Compute the output and the final action increment for every shared word.
    columns = tuple(zip(*rows,strict=True))
    n = len(columns)-1
    def difference(a,b):
        return tuple(y-x for x,y in zip(a,b))
    outputs = []
    probes = []
    for i in range(n+1):
        states = [max(0,min(n,i+d)) for d in range(-h,h+1)]
        outputs.append(tuple(columns[s] for s in states))
        probes.append(tuple(difference(columns[s],columns[min(n,s+1)]) for s in states))
    edges = tuple(tuple(difference(x,y) for x,y in zip(a,b))
                  for a,b in zip(outputs,outputs[1:]))
    probes = tuple(probes)
    active = [outputs[i]!=outputs[i+1] or probes[i]!=probes[i+1] for i in range(n)]
    labels = len(set(probes))
    total = labels
    for k in range(1,n+1):
        blocks = {(probes[j:j+k+1],edges[j:j+k]) for j in range(n-k+1)
                  if active[j] and active[j+k-1]}
        total += (n-k+1)*len(blocks)
    return total,labels


def common(rows,bits,h):
    if h not in (0,1) or not rows or len(rows[0])<2:
        raise ValueError('Invalid horizon or empty table')
    cap = len(rows[0])-1
    radix = 2*(2**bits-1)+1
    full = cap+1+cap*(cap+1)*(2*cap+1)//6
    def project(column):
        v = 0
        for x in column:
            assert type(x) is int and 0<=x<2**bits
            v = radix*v+x
        return v
    projected = tuple(map(project,zip(*rows,strict=True)))
    result = count(projected,h,check=True)
    other,labels = vector_count(rows,h)
    assert result==other and (result==full)==(labels==cap+1)
    return result


def width(c):
    assert c>=1
    return (c-1).bit_length()


def summary(group,individual):
    product = prod(individual)
    assert max(individual)<=group<=min(product,5559936)
    return (max(individual),group,width(group),5559936-group,
            width(product),sum(map(width,individual)))


def collect():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scope'))
    from material_bound import decode
    old = Path(__file__).with_name('ActionCountResults.md').read_text().splitlines()
    data = {}
    for mode in ('neural','analytic','base'):
        raw = decode(mode)
        assert len(raw)==16 and all(len(row)==256 for row in raw)
        for bits in (8,12):
            rows = [tuple(quantize(x,bits)[0] for x in row) for row in raw]
            previous = 0
            for h in (0,1):
                prefix = f'| {mode} | {bits} | {h} |'
                published = [r.strip('|').split('|') for r in old
                             if r.startswith(prefix) and r.count('|')==9]
                individual = [count(row,h) for row in rows]
                assert [(int(r[3]),int(r[5])) for r in published]==list(enumerate(individual))
                joint = common(rows,bits,h)
                assert joint==common(rows[::-1],bits,h) and joint>=previous
                data[mode,bits,h] = summary(joint,individual)
                previous = joint
    return data


def report(data):
    print('# One common transfer versus independent site histories\n')
    print('The [protocol](SharedArchivePlan.md) allows an optional final action '
          'at each of 16 sites. The deficit counts maps lost to equivalence out of '
          '5,559,936. Growth is relative to horizon zero. Product bits round once '
          'for all independent sites. Separate bits round at each site.\n')
    print('| Decoder | Precision | h | Largest site | Common classes | Common bits | Deficit | Growth | Product bits | Separate bits |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for (mode,bits,h),(top,c,w,d,p,s) in data.items():
        growth = c-data[mode,bits,0][1]
        print('| '+' | '.join(map(str,(mode,bits,h,top,c,w,d,growth,p,s)))+' |')
    top,c = data['neural',8,0][:2]
    decision = 'met' if top<=4194304<c else 'missed'
    print(f'\nThe eight-bit neural comparison at horizon zero {decision} the width criterion. '
          'Full map separation requires zero deficit. Sharing changes which histories are '
          'possible, so the width difference is not a compression gain on identical data.\n')
    print('Run `python contact/shared_archive_score.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
