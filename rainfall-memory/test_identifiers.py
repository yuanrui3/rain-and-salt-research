"""Version-specific names tested on artificial geometry, with no archive files."""
from fractions import Fraction
from itertools import product

from archive import collect, HEADER


def refused(lines, expected, v1=True):
    try:
        collect(lines, version_one=v1)
    except ValueError as exc:
        if str(exc)!=expected:
            raise
        return
    raise AssertionError('invalid record accepted')


def run():
    original = [','.join(HEADER)]
    amended = original.copy()
    answers = {}
    enumerated = product([('L','Loam (L)'), ('SL','Sandy loam (SL)'),
                          ('LS','Loamy sand (LS)')], range(1,4), range(4,9))
    for i,((code,name),prep,event) in enumerate(enumerated,1):
        def example(texture,level):
            return f'"{texture}",{event},1,600,0.01,{level},b,1.5,{i}'
        original.append(example(code,'R'+str(prep)))
        amended.append(example(name,prep))
        answers[code,'R'+str(prep),event] = ((Fraction(i),Fraction(3,2)),)
    assert collect(original)==(45,answers)
    assert collect(amended,version_one=True)==(45,answers)
    # Neither spelling mode accepts the other inputs or mixes dialects.
    label = 'texture or preparation'
    refused(amended,label,False)
    refused(original,label)
    refused(amended+original[1:2],label)
    refused(original+amended[1:2],label,False)
    for bad in ('Loam (LS)','Loam','LS','Loam (L) '):
        refused(amended+[amended[1].replace('Loam (L)',bad)],label)
    for level in ('0','4','R1','1.0'):
        refused(amended+[amended[1].replace(',1,b,',','+level+',b,')],label)
    refused(amended[:-1],'incomplete grid')
    refused(amended+[amended[1].replace('1.5','0.999')],'physical range')
    refused(amended+[amended[1].replace('1.5','NaN')],'missing or nonfinite measurement')
    refused(amended+[amended[1].replace('1.5',str(j)) for j in (2,3,4)],
            'more than three distinct pairs in a cell')
    print('PASS 45 exact label translations, original rejection, 16 negative controls')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
