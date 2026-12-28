"""Pin the protocol before reading new scores."""
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parent
plan = root/'CrossFittedClockPlan.md'
assert sha256(plan.read_bytes()).hexdigest()=='9ca638b56a904719cf1a66e4479ce1bd6bb6cb5f61d60b2b68eafe918fb79852'
assert '(CrossFittedClockPlan.md)' in (root/'PondPairing.md').read_text()
assert (root.parent/'penalties/packing.txt').is_file()
print('PASS frozen cross-fit measurement design')
