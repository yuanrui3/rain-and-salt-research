from shade_analysis import run
from floor_report import render

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    print(render(run()))
