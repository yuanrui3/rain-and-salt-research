"""Compare a declared inventory with a separately supplied evidence recipe."""
from dataclasses import dataclass
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor_inputs import Input, audit_inputs


@dataclass(frozen=True)
class Recipe:
    output: str
    cutoff_ms: int
    # Rows are (name, capture, availability), names, and (name, parent tuple).
    receipts: tuple
    constants: tuple
    derived: tuple


def checked_inputs(recipe, nodes, target, cutoff_ms):
    """A matching recipe can still describe a future-conditioned reconstruction."""
    if type(recipe) is not Recipe or any(type(x) is not tuple for x in
                                        (recipe.receipts, recipe.constants, recipe.derived)):
        raise ValueError('sealed recipe required')
    expected = tuple(Input(n, 'recorded', (), t, u) for n, t, u in recipe.receipts)
    expected += tuple(Input(n, 'fixed') for n in recipe.constants)
    expected += tuple(Input(n, 'derived', parents) for n, parents in recipe.derived)
    actual = tuple(nodes)
    audit_inputs(expected, recipe.output, recipe.cutoff_ms)
    report = audit_inputs(actual, target, cutoff_ms)
    if recipe.output != target or recipe.cutoff_ms != cutoff_ms:
        raise ValueError('output or cutoff differs from recipe')
    def manifest(items):
        return {s.name: (s.kind, frozenset(s.parents), s.captured_ms, s.available_ms)
                for s in items}
    if manifest(expected) != manifest(actual):
        raise ValueError('observations, constants or parent edges differ from recipe')
    return report
