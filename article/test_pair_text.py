"""Cross-check the appendix against both reported tables and the pilot summary."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
appendix = (root/'Appendices.md').read_text()
pairs = (root/'coverage/PairResults.md').read_text()
switch = (root/'coverage/SwitchResults.md').read_text()


def rows(text):
    return [[cell.strip() for cell in line.split('|')[1:-1]]
            for line in text.splitlines() if line.startswith('| ')]


for material in ('Neural', 'Analytic'):
    block = pairs.split('## ' + material + ' material')[1].split('## ')[0]
    for field, expected in [('rough',0), ('normal',1)]:
        cells = {r[1]: list(map(int,r[2:])) for r in rows(block) if r[0] == field}
        assert sum(map(sum,cells.values())) == 164
        assert cells['Better'][2] + cells['Worse'][0] == expected
        assert cells['Tie'][0] + cells['Tie'][2] == 5
assert 'one strict reversal in 164 storm pairs' in appendix
assert 'five ties became decisive' in appendix
table = rows(switch)[1:]
assert len(table) == 16 and len({tuple(r[1:]) for r in table}) == 2
for j in (1,2):
    lo, hi = float(table[0][j]), float(table[-1][j])
    assert lo > 0 > hi
    assert f'+{lo:.2f} to −{-hi:.2f} millionths' in appendix
assert 'from 127 to 128 while its frost code stayed at 13' in appendix

# Text consistency only. These records are not available for replay.
pilot = (root/'contact/PilotResults.md').read_text()
paper = (root/'PAPER.md' if (root/'PAPER.md').exists() else root/'Manuscript.md').read_text()
for event, tick in [('First sustained clearance',1507), ('Trace eviction',2700),
                    ('Last observation',3999)]:
    assert f'| {event} | {tick},' in pilot and f'tick {tick}' in paper
assert '209.903 µm' in pilot and '209.903 µm' in paper
assert 'nonpublic logs' in paper and 'permanent deformation' in paper
