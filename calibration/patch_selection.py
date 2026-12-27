"""Propagate four calibration rules through one constructed heater comparison."""
from fractions import Fraction as F
from dataclasses import replace
from copy import deepcopy
from pathlib import Path
import sys
import patches
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'intervention'))
import test_pair as pair

GRID = tuple(range(-8,9))
U = patches.U


def runs():
    base = (pair.branch(False),pair.branch(True))
    for mode in patches.MODES:
        _,cal,_ = patches.compute(*patches.streams(),mode)
        freeze = lambda arms: pair.m.reference(*arms,2,cal)
        original = freeze(base)
        selected = {}
        all_errors = {}
        for j in GRID:
            arms = deepcopy(base)
            arms[1]['signals']['shared']['light'] = .25-j*U
            frozen = freeze(arms)
            for old,new in zip(original[0],frozen[0],strict=True):
                if old.key=='shared':
                    assert replace(new,joint=old.joint,light_change=old.light_change)==old
                    assert new.light_change==-j*U
                else:
                    assert old==new and not old.joint
            exact = pair.candidate(arms)
            options = [exact,deepcopy(exact),deepcopy(exact)]
            options[1]['shared'][1]['material']['light'] = .25
            options[2]['shared'][1]['material']['light'] = .25-6*U*((j>0)-(j<0))
            errors = []
            for candidate in options:
                x,y = candidate['shared']
                difference = y['material']['light']-x['material']['light']
                errors.append(F(abs(difference+j*U)/U))
            all_errors[j] = tuple(errors)
            rows = [pair.m.score(frozen,v) for v in options]
            assert rows==[pair.m.score(frozen,v) for v in reversed(options)][::-1]
            assert frozen==freeze(arms)
            for index,row in enumerate(rows):
                assert row['complete'] and row['eligible']==row['scored']==rows[0]['eligible']
                assert row['state_mae']==0
                if row['eligible']:
                    assert row['mae']==(0.,0.,0.,float(errors[index])*U)
                else:
                    assert row['mae'] is None
            if rows[0]['eligible']:
                selected[j] = all_errors[j]
        yield mode,any(t.joint for t in original[0]),selected,all_errors


def summary(rows):
    if not rows:
        return ('—',)*4
    means = tuple(str(sum(col)/len(rows)) for col in zip(*rows.values(),strict=True))
    a,b = map(F,means[1:])
    return (*means,'no response' if a<b else 'fixed' if b<a else 'tie')


def report():
    selections = {}
    for name,orig,selected,full in runs():
        selections[name] = selected
        print(name,orig,tuple(selected),*summary(selected))
    both = selections['patch'].keys()&selections['pooled'].keys()
    for mode in ('patch','pooled'):
        print('common',mode,*summary({j:selections[mode][j] for j in both}))
    print('unfiltered',*summary(full))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
