"""Check the scope of the material migration claims."""
from test_transfer_text import paper, doc, support

assert 'Saving [one extra bit](penalties/PatchSuffix.md)' in paper
assert 'within one byte level](penalties/PatchRadius.md)' in paper
assert 'Its visibility in a rendered scene remains unknown.' in paper
assert 'Repeating just the overhead light over that window' in paper
assert 'at just one sampled minute' in paper
assert 'each of those identities' in doc
assert 'both candidates were shaded with the **same target material**' in doc
assert len(support) == 36
assert all(len(r) == 12 and len(r[4].split(',')) == 1 for r in support if r[0] != 'peak')
