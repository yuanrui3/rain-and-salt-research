"""Rational oracle and support checks for all paired luminance samples."""
from fractions import Fraction as F
from pathlib import Path
from random import Random
import patches as p


def rational(a,b,mode):
    unit = F(1,8192)
    tables = [dict(stream) for stream in (a,b)]
    assert len(a)==len(b)==len(tables[0])==len(tables[1])==216
    assert set(tables[0])==set(tables[1])
    mult = [F(s,4) for s in (4,2,3,2,4,5)]
    logs,cal,out = p.compute(a,b,mode)
    assert (logs,cal,out)==p.compute(a[::-1],b[::-1],mode)
    rng = Random(510)
    assert (logs,cal,out)==p.compute(rng.sample(a,216),rng.sample(b,216),mode)
    profiles = {'patch':(1,-3,2,0),'pixel':(9,5,4,3),
                'pooled':(1,-3,2,0),'absolute':(5,3,2,2)}
    lines = Path(__file__).with_name('PatchPlan.md').read_text().splitlines()
    source = {}
    for line in lines:
        if line.startswith('| ') and line[2].isdigit():
            cells = line.strip('|').split('|')
            source[int(cells[0])] = [tuple(map(int,x.strip().replace('−','-').split(', '))) for x in cells[1:]]
    assert set(source)==set(range(4))
    nulls = []
    for g,m in enumerate(mult):
        patches,record = logs[g]
        groups = {}
        for kind in (['locked','return'] if g<3 else ['locked','return','positive','negative']):
            means = []
            for j in range(4):
                keys = [(g,kind,j//2,j%2,i) for i in range(3)]
                before,after = [[F(t[key])/unit for key in keys] for t in tables]
                assert before==[128+9*j+i for i in range(3)]
                col = {'locked':0,'return':0,'positive':1,'negative':2}[kind]
                factor = (m/2 if kind=='locked' else m) if col==0 else F(1)
                assert after==[v+factor*t for v,t in zip(before,source[j][col],strict=True)]
                if kind in ('positive','negative') or mode in ('patch','pooled'):
                    value = (sum(after)-sum(before))/3
                else:
                    delta = [abs(x-y) for x,y in zip(before,after)]
                    value = max(delta) if mode=='pixel' else sum(delta)/3
                means.append(value)
                assert patches[kind][j]==float(unit*value)
            if kind in ('positive','negative'):
                assert means==([8,6,7,8] if kind=='positive' else [-6,-8,-9,-7])
            else:
                scale = m/2 if kind=='locked' else m
                assert means==[scale*x for x in profiles[mode]]
                groups[kind] = abs(sum(means)/4) if mode=='pooled' else max(map(abs,means))
        null = max(groups.values())
        nulls.append(null)
        assert record==(unit*null if g<3 else dict(null=unit*null,positive=6*unit,negative=-6*unit))
    bound = max(nulls[:3])+1
    reasons = []
    if not 8>bound:
        reasons.append('challenge too small')
    if max(nulls[3:])>bound:
        reasons.append('unstable null')
    if not 6>bound:
        reasons.append('unresolved response')
    status = ', '.join(reasons) or 'verified'
    assert ('light',unit*bound,status) in cal.values
    assert out['joint']==(not reasons and 8>bound)
    assert all(s=='verified' for k,_,s in cal.values if k!='light')
    return nulls,bound,status,out['joint']


def reject(a,b):
    try:
        p.compute(a,b)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def faults(a,b):
    counts = [0,0]
    for branch,stream in enumerate((a,b)):
        def trial(x):
            return (a,x) if branch else (x,b)
        for i,(key,x) in enumerate(stream):
            short = stream[:i]+stream[i+1:]
            logs,cal,out = p.compute(*trial(short))
            assert [g for g,(_,s) in enumerate(logs) if s is None]==[key[0]]
            assert ('light',None,'missing') in cal.values
            assert not out['joint'] and out['light']=='unavailable'
            counts[0] += 1
            for pixel in range(3):
                if pixel!=key[-1]:
                    duplicate = stream.copy()
                    duplicate[i] = ((*key[:-1],pixel),x)
                    reject(*trial(duplicate))
                    counts[1] += 1
            short[0] = (short[0][0],float('nan'))
            reject(*trial(short))
        for replacement in [(6,'locked',0,0,0),(False,'locked',0,0,0),(0,'return',0,2,0)]:
            reject(*trial([(replacement,0.)]+stream[1:]))
        for bad in (float('inf'),float('-inf'),float('nan'),False):
            reject(*trial([(stream[0][0],bad)]+stream[1:]))
    assert counts==[432,864]


def check():
    a,b = p.streams()
    lines = Path(__file__).with_name('PatchResults.md').read_text().splitlines()
    assert p.MODES==('patch','pixel','pooled','absolute')
    for mode in p.MODES:
        nulls,bound,status,joint = rational(a,b,mode)
        row = [mode,*(f'{float(x):g}' for x in (max(nulls[:3]),bound,max(nulls[3:]))),
               status,'yes' if joint else 'no']
        assert lines.count('| '+' | '.join(row)+' |')==1
    faults(a,b)
    p.report()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
