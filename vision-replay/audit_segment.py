"""Read one trusted local full dual-camera rlog. Output aggregate counters only."""
import argparse
import json
from pathlib import Path
import sys
import warnings
sys.path.insert(0,str(Path(__file__).resolve().parent))
from align import audit, extract
from pairing import pairing


def validate_grid(grid):
    if grid is not None and (type(grid) is not tuple or len(grid)!=3
            or any(type(x) is not int or x<=0 for x in grid) or grid[2]>1_000_000):
        raise ValueError('grid requires positive integer first_ns, step_ns and count up to 1000000')


def grid_report(streams,counts,grid):
    from bridge import replay
    from windows import Point
    from grid_audit import summarize
    # The pairing check already validated per-stream ordering. Request only points,
    # without allocating one-second slots across gaps in a segment.
    end=max(max(s[-1].logged,s[-1].eof) for s in streams)
    trace=tuple(p for _,p in replay(*streams,end+1,end) if p is not None)
    if len(trace)!=counts['models'] or sum(type(p) is Point for p in trace)!=counts['accepted']:
        raise ValueError('replay and inventory coverage differ')
    return summarize(trace,*grid)


def review(events,*,exposures=False,grid=None):
    validate_grid(grid)
    streams=extract(events)
    counts=audit(*streams)
    if not counts['accepted']:
        raise ValueError('no eligible pairs, check full rlog, configuration and schema')
    if exposures:
        from exposure_audit import inspect
        base,phases=inspect(*streams)
        result={'inventory':counts,'pairing':base,'exposures':phases}
    else:
        result={'inventory':counts,'pairing':pairing(*streams)}
    if grid is not None:
        result['grid']=grid_report(streams,counts,grid)
    return result


def read(path,reader,*,exposures=False,grid=None):
    validate_grid(grid)
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('expected a nonempty local segment')
    with warnings.catch_warnings():
        warnings.filterwarnings('error',category=RuntimeWarning)
        return review(reader.from_bytes(path.read_bytes()),exposures=exposures,grid=grid)


def arguments(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_rlog',type=Path)
    parser.add_argument('--exposures',action='store_true',
                        help='include joint frame identity, message and exposure counts')
    parser.add_argument('--grid-ns',nargs=3,type=int,metavar=('FIRST_NS','STEP_NS','COUNT'),
                        help='audit an independent retrospective grid of up to 1000000 ticks')
    parser.add_argument('--narrow-main-wide-extra',action='store_true',required=True,
                        help='confirm the recording configuration independently')
    args=parser.parse_args(argv)
    args.grid=None if args.grid_ns is None else tuple(args.grid_ns)
    try:
        validate_grid(args.grid)
    except ValueError as exc:
        parser.error(str(exc))
    return parser,args


def main():
    parser,args=arguments()
    try:
        from openpilot.tools.lib.logreader import LogReader
    except ImportError:
        parser.error('run in a compatible openpilot Python environment')
    try:
        result=read(args.local_rlog,LogReader,exposures=args.exposures,grid=args.grid)
        print(json.dumps(result,sort_keys=True,indent=2))
    except (ValueError,RuntimeWarning,OSError) as exc:
        parser.error(str(exc))


if __name__=='__main__':
    main()
