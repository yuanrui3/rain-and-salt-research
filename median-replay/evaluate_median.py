from median_study import run
from median_report import report

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions required')
    print(report(*run()))
