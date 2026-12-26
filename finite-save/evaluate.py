"""Run the predeclared fixed-record comparison."""
from reconstruction import run
from report_table import render


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(render(run(),27217))
