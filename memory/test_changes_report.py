"""Cross-reference each displayed threshold budget and the primary decision."""
from changes_table import HERE,table


def check(nights,archive,text):
    rows,display = table(nights,archive)
    assert text.count(display)==1
    assert len([line for line in text.splitlines() if line.startswith('|')])==9
    main = rows['31']
    assert f'{main[1]} of 1,024 histories' in text
    assert f'{main[0]} thresholds' in text
    assert f'{main[2]} affected' in text
    assert text.count('The primary test passed.')==int(main[1]<26)
    assert text.count('The primary test failed.')==int(main[1]>=26)
    assert all(k not in text for k in ('FINDING','BUDGET','TABLE','TITLE'))


if __name__=='__main__':
    from stable_score import load
    training,_ = load(HERE.parent,512)
    archive = (HERE/'changes.txt').read_text().splitlines()
    text = (HERE/'ChangesResults.md').read_text()
    check(training,archive,text)
    for token in ('| 31 |','| 27 |','| Earlier cuts |','of 1,024 histories','The primary test'):
        try:
            check(training,archive,text.replace(token,'?'))
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS threshold witnesses, complete table, five mutations')
