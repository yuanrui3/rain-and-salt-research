"""Read one trusted local full dual-camera rlog. Output aggregate counters only."""
import argparse
import json
from pathlib import Path
import sys
import warnings
sys.path.insert(0,str(Path(__file__).resolve().parent))
from align import audit, extract
from pairing import pairing


def review(events):
    streams=extract(events)
    counts=audit(*streams)
    if not counts['accepted']:
        raise ValueError('no eligible pairs, check full rlog, configuration and schema')
    return {'inventory':counts,'pairing':pairing(*streams)}


def read(path,reader):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('expected a nonempty local segment')
    with warnings.catch_warnings():
        warnings.filterwarnings('error',category=RuntimeWarning)
        return review(reader.from_bytes(path.read_bytes()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_rlog',type=Path)
    parser.add_argument('--narrow-main-wide-extra',action='store_true',required=True,
                        help='confirm the recording configuration independently')
    args=parser.parse_args()
    try:
        from openpilot.tools.lib.logreader import LogReader
    except ImportError:
        parser.error('run in a compatible openpilot Python environment')
    try:
        print(json.dumps(read(args.local_rlog,LogReader),sort_keys=True,indent=2))
    except (ValueError,RuntimeWarning,OSError) as exc:
        parser.error(str(exc))


if __name__=='__main__':
    main()
