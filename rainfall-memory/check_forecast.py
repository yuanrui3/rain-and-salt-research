"""Verify aggregate identities and reported directions without external input."""
from fractions import Fraction as Q
from pathlib import Path

PARTS = (('L','LS','SL'),('R1','R2','R3'),('gap2','gap3','gap4'))
GROUPS = ['all', *(item for levels in PARTS for item in levels)]


def parse(text):
    it = iter(text.splitlines())
    assert next(it)=='channel group n library keep4 apply4 keep_recent apply_recent vs_library vs_keep4'
    assert next(it)=='below_range counts_in_rule_order'
    assert next(it)=='recent_vs_early better tie worse'
    values = {}
    for axis in ('H','T'):
        passed = []
        for name in GROUPS:
            tag,key,count,*payload = next(it).split()
            assert (tag,key)==(axis,name) and int(count)==(27 if name=='all' else 9)
            assert len(payload)==7
            errors = tuple(map(Q,payload[:5]))
            assert min(errors)>=0
            expected = ['tie' if errors[2]==c else 'better' if errors[2]<c else 'worse'
                        for c in errors[:2]]
            assert payload[5:]==expected
            values[axis,name] = errors
            if min(errors[:2])>errors[2]:
                passed.append(name)
        for group in PARTS:
            for i in range(5):
                assert sum(values[axis,p][i] for p in group)==3*values[axis,'all'][i]
        for tag,n in (('below_range',5),('recent_vs_early',3)):
            kind,code,*numbers = next(it).split()
            assert (kind,code)==(tag,axis)
            counts = list(map(int,numbers))
            assert len(counts)==n and min(counts)>=0 and max(counts)<=27
            if n==5:
                assert counts[0]==counts[1]==counts[3]==0
            else:
                assert sum(counts)==27
                early,fresh = values[axis,'all'][2::2]
                if counts[0]==0:
                    assert fresh>=early and (counts[2]>0)==(fresh>early)
                if counts[2]==0:
                    assert early>=fresh and (counts[0]>0)==(early>fresh)
            values[axis,tag] = tuple(counts)
        line = next(it)
        pooled = int('all' in passed)
        strict = int(set(PARTS[0])<=set(passed))
        assert line==f'decision {axis} pooled {pooled} all_textures {strict}'
        values[axis,'decisions'] = (pooled,strict)
    assert next(it,None) is None
    return values


def fmt(v):
    z = round(v*100000)
    return f'{z//100000}.{z%100000:05d}'


def table(values):
    for axis in ('H','T'):
        for group in ('all',*PARTS[0]):
            yield '| '+' | '.join([axis,group,*map(fmt,values[axis,group])])+' |'


def verify(report,notes):
    figures = parse(report)
    shown = [r for r in notes.splitlines() if r.startswith(('| H |','| T |'))]
    assert shown==list(table(figures))
    for axis in ('H','T'):
        a,b,c = figures[axis,'recent_vs_early']
        assert notes.count(f'| {axis} refresh | {a} | {b} | {c} |')==1
        invalid = figures[axis,'below_range']
        assert notes.count(f'| {axis} below range | '+' | '.join(map(str,invalid))+' |')==1


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    root = Path(__file__).resolve().parent
    verify((root/'forecast.txt').read_text('ascii'),(root/'Transfer.md').read_text('utf8'))
    print('PASS all 100 means, partitions, decisions, table, refresh and range counts')
