"""Check reader-facing timeline against the continuous restart reports."""
from pathlib import Path


def table(path):
    return [[v.strip() for v in row.strip('|').split('|')] for row in path.read_text().splitlines()
            if row.startswith('| ')]


def verify(root):
    guide = root/'RestartGuide.md'
    records = table(guide)[1:]
    assert [r[0] for r in records]==['3 °C','8 °C','Heat reset to zero']
    model = [r for r in table(root/'RestartResults.md') if len(r)==7 and r[1].isdigit()][:3]
    assert [r[0] for r in model]==['Mild then strong','Strong then mild','Reset']
    material = next(row for row in table(root/'RestartMaterialResults.md') if row[:2]==['Exact','Byte'])
    for row,source,active in zip(records,model,material[2:5],strict=True):
        expected = [int(v) for v in source[1:4]+[active]]
        assert row[1:]==[f'{v//60}:{v%60:02d}' for v in expected]
    assert int(material[3])<70*60<int(material[2])
    assert (root/'restart.svg').is_file()
    print('Reader timeline agrees with the continuous and registered results')


if __name__=='__main__':
    verify(Path(__file__).resolve().parent)
