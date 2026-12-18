"""Recompute each released case and the numerical entries of the index."""
from pathlib import Path
from study import report, row, simulate
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reproduce import compare_lines

folder = Path(__file__).resolve().parent
present = set(folder.glob('case-*.md'))
rows = []
for case in range(12):
    file = folder / f'case-{case:02d}.md'
    if file in present:
        result = simulate(case)
        compare_lines(report(case, result), file.read_text(), file.name)
        rows.append(row(case, result))
        present.remove(file)
assert not present
table = (folder/'REPORT.md').read_text().split('|---|---|---:|---:|---:|\n')
assert len(table) == 2
compare_lines(''.join(rows), table[1], 'exposure index')
print(f'PASS {len(rows)} released exposure cases')
