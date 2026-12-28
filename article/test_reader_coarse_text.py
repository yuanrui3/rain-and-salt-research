"""Keep the coarse baseline's two error labels distinct in the paper."""
from pathlib import Path
from decimal import Decimal as D
HERE=Path(__file__).resolve().parent

def check(paper,note,report):
    rows=report.splitlines()
    assert rows[:2]==['coarse schedules frost_changes 0 roughness_contrast_drift 0.0',
                      'schedule endpoint_MAE contrast_MAE']
    assert 'Mean absolute endpoint error | Mean absolute contrast error' in note
    assert '164 pairs × 2 histories × 16 sites' in note
    assert '164 pairs × 16 sites' in note
    for key,row in zip(('early','late','average'),rows[2:],strict=True):
        time,endpoint,contrast=row.split()
        assert time==key
        if key!='average':
            assert f'| {time.title()} | {endpoint} | {contrast} |' in note
        else:
            target=(f'Its mean absolute roughness error was {D(endpoint):.8f} at individual endpoints '
                    f'and {D(contrast):.8f} for the [wet-first minus dry-first contrast](ReaderCoarse.md).')
            assert target in paper
    assert 'Its roughness error was still' not in paper
    assert 'ten-second reference coverage for each history' in paper
    assert 'eight-bit frost' in paper and 'zero coverage' in paper
    assert 'every branch' in paper
    assert '0.00041013 mm' in note

if __name__=='__main__':
    assert __debug__
    check(*[(HERE/k).read_text() for k in ('ShortPaper.md','ReaderCoarse.md','reader-coarse.txt')])
