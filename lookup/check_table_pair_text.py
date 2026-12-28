"""Trace the two uncertain comparisons back to paired interval rows."""
from pathlib import Path
import numpy as np
from table_pairs import parse

def check(note,rows):
    archive=parse(rows)
    uncertain=[]
    for (split,source),values in archive.items():
        assert np.all(values[0]>0)
        for col in range(4):
            if values[1,col]<=0:
                assert values[2,col]>=0
                uncertain.append((split,source,col))
    assert uncertain==[('longer','stream',2),('longer','stream',3)]
    assert '22 of these 24 comparisons' in note
    for col,label in enumerate(['Weather order','Idling versus parking'],2):
        mean,low,high=archive['longer','stream'][:,col]
        row=f'| {label} | {mean:+.8f} | [{low:+.8f}, {high:+.8f}] |'.replace('-','−')
        assert note.count(row)==1
    assert 'Neither interval establishes equivalence.' in note

if __name__=='__main__':
    d=Path(__file__).resolve().parent
    rows=(d/'results.txt').read_text().splitlines()
    note=(d/'TablePairAudit.md').read_text()
    check(note,rows)
    for value in ['22 of these 24','+0.00002281','−0.00001876','Neither interval establishes equivalence.']:
        try:check(note.replace(value,'altered'),rows)
        except AssertionError:continue
        raise AssertionError(value)
    print('PASS 24 intervals and four text mutations')
