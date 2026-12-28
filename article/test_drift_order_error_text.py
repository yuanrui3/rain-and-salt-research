from pathlib import Path
root = Path(__file__).resolve().parent
text = (root/'DriftOrderError.md').read_text()
report = (root/'drift-order-error.txt').read_text().splitlines()
def budget(k):
    return '2⁻'+k.translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹'))
for line,title in zip(report[2:],('Any direction','Parallel to the unit vector'),strict=True):
    _,_,k,*flags = line.split()
    row = [title,budget(k)]+['Pass' if int(flag) else 'Open' for flag in flags]
    assert '| '+' | '.join(row)+' |' in text
assert 'Open means this bound is inconclusive' in text
assert '2⁻²² | 2⁻¹⁴ | 2⁻¹¹ | 2⁻⁸' in text
