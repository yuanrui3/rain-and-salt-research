"""Corrupt report entries in memory and check the contact score audit."""
from pathlib import Path
from verify_lit import check


def run():
    path = Path(__file__).with_name('lit.txt')
    records = path.read_text().splitlines()
    check('\n'.join(records))
    rejects = 0
    for i,line in enumerate(records[3:],3):
        parts = line.split()
        if parts[0]=='clip':
            indices = [3]
        elif parts[0]=='terms':
            indices = [3,4,5]
        else:
            indices = [4,5,6,7,8]
            if parts[0]=='group':
                indices.extend([9,10])
        for index in indices:
            bad = parts.copy()
            bad[index] = 'invalid' if index==8 else '-13'
            changed = records.copy()
            changed[i] = ' '.join(bad)
            try:
                check('\n'.join(changed))
            except AssertionError:
                rejects += 1
            else:
                raise AssertionError((i,index))
    print('PASS',rejects,'altered lighting records')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
