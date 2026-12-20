"""Verify reported counts, worked example, controls and manuscript summary."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(notes, paper):
    data = [s.split() for s in (HERE/"appearance.txt").read_text().splitlines()]
    def one(*key):
        row, = [r[len(key):] for r in data if r[:len(key)] == list(key)]
        return row
    expected = []
    examples = []
    for ch, title in (("rough", "Roughness"), ("normal", "Normal")):
        numbers = []
        for m, name in (("neural", "Network"), ("table", "Table"), ("base", "Base"),
                        ("zero", "Omit action")):
            counts = []
            for test in ("bound", "collapse"):
                w, t, l, resolved = one("distinct", ch, m, test)
                assert resolved == "8"
                if m in ("neural", "table"):
                    assert w == "8"
                if m == "base" and ch == "rough":
                    assert w == ("1" if test == "bound" else "8")
                counts.append(" / ".join((w, t, l)))
            expected.append([title, name, *counts])
            h, e, bias, _, avg, *_ = one("pair", "both_sums", "continuous", ch, m)
            if not numbers:
                numbers.append(float(h))
            numbers.append(float(e))
            if ch == "rough" and m == "base":
                assert float(bias) > float(h) and float(avg) > float(e)
                assert f"average error of {float(avg):.8f}" in notes
                assert f"bias alone was {float(bias):.8f}" in notes
            assert not any(map(float, one("control", "dry", ch, m)))
            assert f"{float(one('control', 'near', ch, m)[0]):.5e}" in notes
        examples.append([title, *(f"{v:.8f}" for v in numbers)])
    assert one("pair", "masks", "grid", "rough", "base")[-2] == "win"
    rows = [s.strip("| ").split(" | ") for s in notes.splitlines()
            if s.startswith(("| Roughness |", "| Normal |"))]
    assert rows == expected + examples
    assert "0.00875866" in notes
    assert "each beat that midpoint on all eight pairs" in paper
    assert "on all eight but beat the target midpoint on only one" in paper
    assert "at least 0.276 times" in paper


if __name__ == "__main__":
    notes = (HERE/"AppearanceResults.md").read_text()
    paper = HERE.parent/"PAPER.md"
    if not paper.exists():
        paper = HERE.parent/"Manuscript.md"
    main = paper.read_text()
    check(notes, main)
    for token in ("1 / 0 / 7", "0.00001612", "1.85634e-08", "0.01391217",
                  "on only one", "0.276 times"):
        try:
            check(notes.replace(token, "?"), main.replace(token, "?"))
        except AssertionError:
            continue
        raise AssertionError(token)
    print("Appearance tables, summary and six rejected edits passed")
