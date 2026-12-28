"""Keep archived protocol text intact and partition labels consistent."""
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
for name, digest in [
    ('PatchStormPlan.md', '9808cb457b2f8a9ed33ff7c33e7d54add27060dd1ee2beb145834d9242dc15ee'),
    ('PatchCollisionPlan.md', '8d9a0b5a1c9ffac7c9c44ba4b6e7274a46a62031835ad3ec4d9b23bb761a9e59'),
]:
    assert sha256((here/name).read_bytes()).hexdigest() == digest

rows = (here/'patch-source-audit.txt').read_text().splitlines()
counts = list(map(int, rows[0].split()[7:]))
assert len(counts) == 5 and sum(counts) == 164
note = (here/'PatchSource.md').read_text()
assert '| Pairs | ' + ' | '.join(map(str, counts)) + ' |' in note
assert 'training partition' in note and '128-pair development partition' in note
for name in ['PatchStorm.md', 'PatchCollision.md', 'PatchMemory.md', '../article/SkipRecords.md']:
    doc = (here/name).read_text()
    assert 'PatchSource.md)' in doc and 'training' in doc
    assert '164 development' not in doc and 'synthetic development storms' not in doc
for mode in ('reference', 'neural'):
    assert f'actual {mode} current 16 triple 13 below tolerance 3' in rows
    assert f'unit {mode} current 6 triple 0 below tolerance 0' in rows
    assert f'cold {mode} ever 13 maximum 30 radius 15' in rows
    assert f'thaw {mode} ever 0 maximum 0 radius 0' in rows
