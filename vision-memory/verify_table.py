"""Recompute all synthetic rows and require exact agreement with the Markdown table."""
import contextlib
import io
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from memory_control import check


def verify():
    with contextlib.redirect_stdout(io.StringIO()) as stream:
        check()
    actual=stream.getvalue()
    saved=(ROOT/'MemoryTable.md').read_text(encoding='utf8')
    header='| Case |'
    if (saved.count(header)!=1 or len(actual.splitlines())!=62
            or actual!=saved[saved.index(header):]):
        raise ValueError('unexpected synthetic memory table')
    print('PASS 60 exact rows against the stored table')


if __name__=='__main__':
    assert __debug__
    verify()
