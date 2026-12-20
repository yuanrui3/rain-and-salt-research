"""Invented vectors only. Exercise witness selection and table mutations."""
from contextlib import redirect_stdout
from io import StringIO
from random import Random
from tail_report import summarize
from verify_tails import verify


def run():
    rng = Random(83071)
    cases = [("cross", (3., 0.), (2., 2.)), ("equal", (2., 1.), (1., 2.)),
             ("tiny", (2.**-35, 0.), (0., 0.)), ("zero", (0.,), (0.,))]
    for i in range(40):
        n = rng.randint(1, 18)
        def values():
            return tuple(rng.randint(0, 50)/16 for _ in range(n))
        cases.append(("case"+str(i), values(), values()))
    with redirect_stdout(StringIO()) as output:
        for row in cases:
            summarize(*row)
    text = output.getvalue()
    verify(text.splitlines(), cases)
    for key, field, replacement in (("tail cross 1", 3, "0"), ("channel cross", 4, "0"),
                                    ("witness cross high", 0, "bad"), ("extreme cross min", 3, "1"),
                                    ("witness cross high", 4, "1"), ("witness cross low", 5, "0"),
                                    ("tail tiny 1", 4, "zero")):
        lines = text.splitlines()
        i = next(i for i, s in enumerate(lines) if s.startswith(key))
        tokens = lines[i].split()
        assert tokens[field] != replacement
        tokens[field] = replacement
        lines[i] = " ".join(tokens)
        try:
            verify(lines, cases)
        except AssertionError:
            continue
        raise AssertionError(key)
    print("Verified 44 invented cases and rejected seven corrupted rows")


if __name__ == "__main__":
    run()
