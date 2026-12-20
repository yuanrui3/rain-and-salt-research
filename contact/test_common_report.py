"""Check the two summary tables and manuscript against the replay."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(article, main):
    data = [s.split() for s in (HERE/"common_loss.txt").read_text().splitlines()]
    def find(*key):
        return [r[len(key):] for r in data if r[:len(key)] == list(key)]
    (off, on, tag, left, right), = find("totals")
    assert tag == "active_sites" and f"{off} and {on} mm" in article
    assert f"{left} upper left" in article and f"{right} upper right" in article
    steps = find("step")
    assert len(steps) == 16 and not any(int(r[2]) for r in steps)
    assert f"{len(steps)*int(left)} decreases" in article
    assert f"{min(float(r[1]) for r in steps):.6e}" in article
    expected = []
    for name, title in (("analytic", "Analytic"), ("linear", "Linear base"),
                        ("repeat", "Repeated input")):
        for field, label in (("rough", "Roughness"), ("normal", "Normal")):
            (gap, half, flag), = find("gap", name, field)
            assert int(flag) == int(name == "analytic")
            if name == "analytic":
                assert f"{float(gap):.6f}" in main
            else:
                assert float(gap) == 0
            expected.append([title, label, f"{float(gap):.9f}", f"{float(half):.9f}"])
    results = find("original")
    assert len(results) == 40 and all(d == r and given == "1" for _, _, d, r, given in results)
    assert "all 40 original combinations" in main and "One additional wet depth" in main
    for method, label in (("masks", "None"), ("stamp_sum", "Stamped total"),
                          ("both_sums", "Both totals"), ("one_depth", "One depth"),
                          ("two_depths", "Two depths")):
        rows = [r[2:] for r in results if r[1] == method]
        assert len(rows) == 8
        expected.append([label, *(str(sum(map(int, col))) for col in zip(*rows, strict=True))])
    actual = [s.strip("| ").split(" | ") for s in article.splitlines()
              if s.startswith("| ") and not s.startswith(("| Material and", "| Extra readings"))]
    assert actual == expected


if __name__ == "__main__":
    report = (HERE/"CommonResults.md").read_text()
    path = HERE.parent/"PAPER.md"
    paper = (path if path.exists() else HERE.parent/"Manuscript.md").read_text()
    check(report, paper)
    for phrase in ("637/32", "384 decreases", "1.579868e-06", "0.000258589",
                   "6 | 6 | 8", "all 40 original", "0.001189", "0.000517 RMS"):
        try:
            check(report.replace(phrase, "?"), paper.replace(phrase, "?"))
        except AssertionError:
            continue
        raise AssertionError(phrase)
    print("Both tables and paper checked, eight altered claims rejected")
