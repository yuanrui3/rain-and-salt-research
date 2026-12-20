"""Check both tables against all five reported channels."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = (("ice", "Thickness"), ("byte_rough", "Roughness, byte"),
          ("byte_normal", "Normal, byte"), ("continuous_rough", "Roughness, continuous"),
          ("continuous_normal", "Normal, continuous"))


def tables():
    data = [s.split() for s in (HERE/"tail_scores.txt").read_text().splitlines()]
    def one(*key):
        row, = [r[len(key):] for r in data if r[:len(key)] == list(key)]
        return row
    first, second = [], []
    for name, text in LABELS:
        rms, _, p, n, z, small = one("channel", name)
        worst = one("tail", name, "1")[0]
        mean = one("tail", name, "164")[0]
        first.append([text, *(f"{float(x)*1e6:+.3f}" for x in (rms, worst, mean))])
        def extreme(which):
            k, value = one("extreme", name, which)
            return f"{float(value)*1e6:+.3f} ({k})"
        second.append([text, extreme("min"), extreme("max"), " / ".join([p, n, z, small])])
    for name, tag, value, effect in (("ice", "high", "0.005523655", "4.89948"),
                                   ("byte_rough", "low", "0.001941260", "-5.60152")):
        _, t, gap, _ = one("witness", name, tag)
        assert f"{float(t):.9f}" == value and f"{float(gap)*1e7:.5f}" == effect
        opposite = "positive" if name == "ice" else "negative"
        found = [k for k in range(1, 165) if one("tail", name, str(k))[1] == opposite]
        assert found == ([1] if name == "ice" else list(range(2, 9)))
    for name in ("byte_normal", "continuous_rough", "continuous_normal"):
        assert one("witness", name, "low") == ["none"]
    return first, second


def check(text):
    expected = tables()
    rows = [s.strip("| ").split(" | ") for s in text.splitlines()
            if s.startswith(("| Thickness |", "| Normal,", "| Roughness,"))]
    assert rows == expected[0] + expected[1]
    for word in ("0.005523655", "4.89948", "0.001941260", "5.60152", "through k = 8"):
        assert word in text


if __name__ == "__main__":
    report = (HERE/"TailResults.md").read_text()
    check(report)
    for table in tables():
        for row in table:
            key = " | ".join(row)
            try:
                check(report.replace(key, "wrong"))
            except AssertionError:
                continue
            raise AssertionError("missed table edit")
    print("Both tables match, ten corrupted rows rejected")
